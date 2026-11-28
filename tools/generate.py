#!/usr/bin/env python3
#
# This file is part of milkycode GitHub profiles.
#
# Copyright (c) 2026 milkycode GmbH, Cologne, Germany
# https://milkycode.com
# All rights reserved.
#
# This source code is proprietary and confidential. Unauthorized copying,
# modification or distribution of this file, via any medium, is strictly
# prohibited unless permitted by a written agreement with milkycode GmbH.
#
# SPDX-License-Identifier: LicenseRef-milkycode-proprietary
#
"""Draw the images of the profile README.

    python tools/generate.py              everything; the live pieces only with a token
    python tools/generate.py --static     only what never changes
    python tools/generate.py --live       only the pieces drawn from GitHub data (cards, commit milky way)

The live pieces read GitHub's GraphQL API with the token in GITHUB_TOKEN or GH_TOKEN.
Without one they are left as they are. When the API fails, nothing is written and the
script exits with an error, so the workflow run shows it.
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sky import pieces  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def graphql(query, token):
    req = urllib.request.Request(
        'https://api.github.com/graphql',
        data=json.dumps({'query': query}).encode(),
        headers={'Authorization': f'bearer {token}', 'User-Agent': 'milkycode-profile-sky',
                 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get('errors'):
        raise RuntimeError(json.dumps(body['errors']))
    return body['data']


def fetch(cfg, token):
    """Star counts of the repos on the cards and, for a person, the contribution calendar."""
    repos = sorted({c['repo'] for c in cfg['cards'] if c.get('repo')})
    parts = [f'r{i}: repository(owner: "{r.split("/")[0]}", name: "{r.split("/")[1]}") {{ stargazerCount }}'
             for i, r in enumerate(repos)]
    if cfg.get('commits'):
        parts.append(f'user(login: "{cfg["login"]}") {{ contributionsCollection {{ contributionCalendar {{ '
                     'totalContributions weeks { contributionDays { date contributionCount weekday } } } } }')
    data = graphql('query { ' + ' '.join(parts) + ' }', token)
    stars = {r: data[f'r{i}']['stargazerCount'] for i, r in enumerate(repos)}
    calendar = data['user']['contributionsCollection']['contributionCalendar'] if cfg.get('commits') else None
    return stars, calendar


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--static', action='store_true', help='only the pieces that never change')
    ap.add_argument('--live', action='store_true', help='only the pieces drawn from GitHub data')
    ap.add_argument('--profile', default=os.path.join(ROOT, 'tools', 'profile.json'))
    args = ap.parse_args()
    with open(args.profile, encoding='utf-8') as fh:
        cfg = json.load(fh)
    cfg['out'] = os.path.join(ROOT, cfg['out'])
    os.makedirs(cfg['out'], exist_ok=True)
    do_static = not args.live
    do_live = not args.static
    if do_static:
        for piece in pieces.STATIC:
            if piece is pieces.more_bar and 'more' not in cfg:
                continue
            if piece in (pieces.theo_bar, pieces.theo_awake) and not cfg.get('theo'):
                continue
            piece(cfg)
            print('drew', piece.__name__)
    if do_live:
        token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
        if not token:
            if args.live:
                sys.exit('The live pieces need a token in GITHUB_TOKEN or GH_TOKEN.')
            print('no token: cards and commit milky way left as they are')
            return
        stars, calendar = fetch(cfg, token)
        pieces.cards(cfg, stars)
        print('drew cards', stars)
        if calendar:
            pieces.commits(cfg, calendar)
            print('drew commits', calendar['totalContributions'])


if __name__ == '__main__':
    main()
