#!/usr/bin/env python3
from __future__ import annotations
import argparse, json, re, subprocess, time, statistics, os, signal
from collections import Counter, deque
from pathlib import Path
import psutil

JAR = Path('/mnt/data/forge_extract/forge-gui-desktop-2.0.13-jar-with-dependencies.jar')
DEFAULT_DECKS = ['alexios_v12_candidate_A_100.dck','deck2.dck','deck3.dck','deck4.dck']
RESULT_MARKER = 'Game Result: Game 1 ended'
GAMEPLAY_MARKER = 'Simulation mode'

EVENT_PATTERNS = [
    ('game_result', re.compile(r'Game Result:')),
    ('game_outcome', re.compile(r'Game Outcome:')),
    ('match_result', re.compile(r'Match Result:')),
    ('zone_correction', re.compile(r'Correcting zone for ')),
    ('invalid_attack', re.compile(r'AI Attack declaration invalid')),
    ('warning', re.compile(r'^Warning:')),
]

def kill_tree(pid: int) -> None:
    try:
        parent = psutil.Process(pid)
    except psutil.NoSuchProcess:
        return
    procs = parent.children(recursive=True) + [parent]
    for proc in reversed(procs):
        try: proc.kill()
        except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    psutil.wait_procs(procs, timeout=3)

def tree_cpu_percent(pid: int) -> float:
    try:
        root = psutil.Process(pid)
        procs = [root] + root.children(recursive=True)
    except psutil.NoSuchProcess:
        return 0.0
    total = 0.0
    for proc in procs:
        try: total += proc.cpu_percent(interval=None)
        except (psutil.NoSuchProcess, psutil.AccessDenied): pass
    return total

def classify_line(line: str) -> str | None:
    s = line.strip()
    for name, pattern in EVENT_PATTERNS:
        if pattern.search(s): return name
    return None

def run_one(i: int, decks: list[str], logdir: Path, hard_timeout_s: float, poll_s: float,
            soft_stall_s: float, repeat_limit: int, calibration_only: bool) -> dict:
    cmd = ['xvfb-run','-a','java','-Xmx3072m','-Dsentry.dsn=','-jar',str(JAR),
           'sim','-d',*decks,'-n','1','-f','Commander','-c','60','-q']
    log = logdir / f'game_{i:03d}.log'
    timeline_path = logdir / f'game_{i:03d}_telemetry.jsonl'
    started = time.monotonic()
    completed = False
    termination_reason = None
    last_size = 0
    last_growth = started
    last_meaningful = started
    gameplay_started_at = None
    max_silent = 0.0
    lines_seen = 0
    event_counts = Counter()
    recent_events = deque(maxlen=max(10, repeat_limit))
    cpu_samples = []
    suspicion_samples = []

    with log.open('w', encoding='utf-8') as fh, timeline_path.open('w', encoding='utf-8') as tf:
        p = subprocess.Popen(cmd, cwd=JAR.parent, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
        # prime CPU counters
        time.sleep(0.15)
        tree_cpu_percent(p.pid)
        while True:
            now = time.monotonic(); elapsed = now - started
            if p.poll() is not None:
                try:
                    text_now = log.read_text(encoding='utf-8', errors='replace')
                except OSError:
                    text_now = ''
                completed = RESULT_MARKER in text_now
                termination_reason = 'completed_process_exit' if completed else 'process_exit'
                try: os.killpg(p.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError): pass
                break

            try:
                text = log.read_text(encoding='utf-8', errors='replace')
            except OSError:
                text = ''
            size = len(text.encode('utf-8', errors='replace'))
            if size > last_size:
                last_growth = now
                new_lines = text.splitlines()[lines_seen:]
                lines_seen += len(new_lines)
                for line in new_lines:
                    if GAMEPLAY_MARKER in line and gameplay_started_at is None:
                        gameplay_started_at = now
                    et = classify_line(line)
                    if et:
                        event_counts[et] += 1
                        last_meaningful = now
                        recent_events.append((et, line.strip()))
                last_size = size

            if RESULT_MARKER in text:
                completed = True
                termination_reason = 'completed'
                try: os.killpg(p.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError): kill_tree(p.pid)
                break

            cpu = tree_cpu_percent(p.pid)
            cpu_samples.append(cpu)
            silence = now - last_growth
            max_silent = max(max_silent, silence)

            repeated = False
            repeated_event = None
            if len(recent_events) >= repeat_limit:
                tail = list(recent_events)[-repeat_limit:]
                if len({x[1] for x in tail}) == 1:
                    repeated = True; repeated_event = tail[0][0]

            low_cpu = len(cpu_samples) >= 5 and statistics.mean(cpu_samples[-5:]) < 2.0
            soft_suspect = bool(gameplay_started_at and silence >= soft_stall_s and low_cpu)
            loop_suspect = bool(gameplay_started_at and repeated)
            if soft_suspect or loop_suspect:
                suspicion_samples.append({
                    'elapsed': round(elapsed,2), 'silence': round(silence,2),
                    'cpu5_mean': round(statistics.mean(cpu_samples[-5:]),2) if len(cpu_samples)>=5 else None,
                    'soft_suspect': soft_suspect, 'loop_suspect': loop_suspect,
                    'repeated_event': repeated_event,
                })
                # During calibration we only observe; after calibration, conservative kill requires both.
                if not calibration_only and soft_suspect and loop_suspect:
                    termination_reason = 'heuristic_deadlock'
                    kill_tree(p.pid)
                    break

            tf.write(json.dumps({
                'elapsed': round(elapsed,3), 'log_bytes': size,
                'seconds_since_growth': round(silence,3), 'cpu_tree_percent': round(cpu,2),
                'gameplay_started': gameplay_started_at is not None,
                'events': dict(event_counts),
            }) + '\n'); tf.flush()

            if elapsed >= hard_timeout_s:
                termination_reason = 'hard_timeout'
                try: os.killpg(p.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError): kill_tree(p.pid)
                break
            time.sleep(poll_s)

        try: os.killpg(p.pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            if p.poll() is None: kill_tree(p.pid)

    text = log.read_text(encoding='utf-8', errors='replace')
    completed = completed or RESULT_MARKER in text
    winner = re.search(r'Game Result: Game 1 ended.*? (Ai\(\d\)-.*?) has won!', text)
    turn = re.search(r'Game Outcome: Turn (\d+)', text)
    game_ms = re.search(r'Game Result: Game 1 ended in (\d+) ms', text)
    elapsed_total = time.monotonic() - started
    return {
        'game': i, 'seconds': round(elapsed_total,2), 'forge_game_ms': int(game_ms.group(1)) if game_ms else None,
        'completed': completed, 'termination_reason': termination_reason,
        'winner': winner.group(1) if winner else None, 'turn': int(turn.group(1)) if turn else None,
        'invalid_attack_warnings': text.count('AI Attack declaration invalid'),
        'zone_corrections': text.count('Correcting zone for Alexios'),
        'unsupported_cards': sorted(set(re.findall(r'Card not found: (.+)', text))),
        'max_silent_seconds': round(max_silent,2),
        'mean_cpu_percent': round(statistics.mean(cpu_samples),2) if cpu_samples else None,
        'min_cpu_percent': round(min(cpu_samples),2) if cpu_samples else None,
        'suspicion_count': len(suspicion_samples),
        'first_suspicion': suspicion_samples[0] if suspicion_samples else None,
        'event_counts': dict(event_counts),
        'log_path': str(log), 'telemetry_path': str(timeline_path),
    }

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--games', type=int, default=10)
    ap.add_argument('--hard-timeout', type=float, default=65)
    ap.add_argument('--poll', type=float, default=0.5)
    ap.add_argument('--soft-stall', type=float, default=10)
    ap.add_argument('--repeat-limit', type=int, default=5)
    ap.add_argument('--active-kill', action='store_true', help='Enable conservative heuristic kill (soft stall AND repeated event loop).')
    ap.add_argument('--out', type=Path, default=Path('/mnt/data/cornbread_v12/reports/alexios_candidate_A_watchdog_v13_calibration.json'))
    args = ap.parse_args()
    logdir = Path('/mnt/data/cornbread_v12/logs/watchdog_v13'); logdir.mkdir(parents=True, exist_ok=True)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    results=[]
    for i in range(1,args.games+1):
        r=run_one(i,DEFAULT_DECKS,logdir,args.hard_timeout,args.poll,args.soft_stall,args.repeat_limit,not args.active_kill)
        results.append(r); args.out.write_text(json.dumps(results,indent=2),encoding='utf-8'); print(json.dumps(r),flush=True)
    completed=[r for r in results if r['completed']]
    failed=[r for r in results if not r['completed']]
    summary={
        'attempted':len(results),'completed':len(completed),'failed':len(failed),
        'termination_reasons':dict(Counter(r['termination_reason'] for r in results)),
        'mean_completed_seconds':round(statistics.mean(r['seconds'] for r in completed),2) if completed else None,
        'median_completed_seconds':round(statistics.median(r['seconds'] for r in completed),2) if completed else None,
        'mean_failed_seconds':round(statistics.mean(r['seconds'] for r in failed),2) if failed else None,
        'max_silent_completed':max((r['max_silent_seconds'] for r in completed),default=None),
        'max_silent_failed':max((r['max_silent_seconds'] for r in failed),default=None),
        'completed_with_suspicion':sum(r['suspicion_count']>0 for r in completed),
        'failed_with_suspicion':sum(r['suspicion_count']>0 for r in failed),
        'active_kill':args.active_kill,
    }
    sp=args.out.with_name(args.out.stem+'_summary.json'); sp.write_text(json.dumps(summary,indent=2),encoding='utf-8'); print(json.dumps(summary,indent=2))

if __name__=='__main__': main()
