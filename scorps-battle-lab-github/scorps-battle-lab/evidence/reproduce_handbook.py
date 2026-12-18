"""Portfolio audit helper, written after the historical work.

Usage: python reproduce_handbook.py COLLECTION_JSON HANDBOOK_JSON DRILLS_JSON
Verify the 96 archived raw opening-hand histograms and first three deals per
deck. Verify named cards in advanced drills against the exact deck inventory.
This is not a gameplay simulator or comprehensive rules validation.
"""
import argparse
import collections
import hashlib
import json
import random
from pathlib import Path

def read(path):
    return json.loads(Path(path).read_bytes())

def verify(collection_path, handbook_path, drills_path):
    collection = read(collection_path)
    handbook = read(handbook_path)
    drills = read(drills_path)
    sha = hashlib.sha256(Path(collection_path).read_bytes()).hexdigest()
    assert sha == handbook['source_sha256'] == drills['collection_sha256']
    by_id = {row['id']: row['detail'] for row in collection['decks']}
    total_hist = collections.Counter()
    counts = {'profiles':len(handbook['pilot_profiles']), 'sampled_decks':0,
              'opening_hands':0, 'matching_histograms':0,
              'matching_first_three_hand_sequences':0, 'drills':len(drills['drills']),
              'drill_decks':len({x['deck_id'] for x in drills['drills']}),
              'matching_card_references':0}
    for profile in handbook['pilot_profiles']:
        diagnostic = profile.get('opening_hand_diagnostic')
        if diagnostic is None:
            continue
        inventory = by_id[profile['deck_id']]['cards']
        library = [(card['name'], 'Land' in card['type_line'].split(' // ')[0])
                   for card in inventory if card['zone'] == 'main'
                   for _ in range(card['quantity'])]
        rng = random.Random(diagnostic['seed'])
        histogram = collections.Counter()
        first_three = []
        for i in range(diagnostic['samples']):
            hand = rng.sample(library, 7)
            land_count = sum(entry[1] for entry in hand)
            histogram[str(land_count)] += 1
            if i < 3:
                first_three.append({'cards':[entry[0] for entry in hand],
                                    'front_face_lands':land_count})
        assert all(histogram[str(i)] == diagnostic['land_histogram'].get(str(i),0)
                   for i in range(8)), profile['name']
        assert first_three == diagnostic['first_three_hands'], profile['name']
        counts['sampled_decks'] += 1
        counts['opening_hands'] += diagnostic['samples']
        counts['matching_histograms'] += 1
        counts['matching_first_three_hand_sequences'] += 1
        total_hist.update(histogram)
    assert total_hist == collections.Counter(handbook['summary']['land_histogram'])
    for drill in drills['drills']:
        names = {card['name'] for card in by_id[drill['deck_id']]['cards']}
        for name in drill['cards']:
            assert name in names, (drill['id'], name)
            counts['matching_card_references'] += 1
    counts['collection_sha256'] = sha
    counts['land_histogram'] = {str(i):total_hist[str(i)] for i in range(8)}
    counts['scope'] = 'Raw random draws and card inventory references only; no rules outcomes or full-game validation'
    return counts

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection')
    parser.add_argument('handbook')
    parser.add_argument('drills')
    args = parser.parse_args()
    print(json.dumps(verify(args.collection,args.handbook,args.drills),indent=2))
