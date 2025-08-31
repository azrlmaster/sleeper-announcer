import argparse
import os
from dotenv import load_dotenv

from . import sleeper
from . import gemini
from . import email_client
from .prompts import REVIEW_PROMPT_TEMPLATE, PROJECTION_PROMPT_TEMPLATE

def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="Generate fantasy football summaries.")
    parser.add_argument("type", choices=["review", "projection"], help="The type of summary to generate.")
    parser.add_argument("week", type=int, help="The week to analyze.")
    args = parser.parse_args()

    # Get credentials from environment variables
    league_id = os.getenv("SLEEPER_LEAGUE_ID")
    my_user_id = os.getenv("MY_SLEEPER_USER_ID")
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    email_sender = os.getenv("EMAIL_SENDER")
    email_recipient = os.getenv("EMAIL_RECIPIENT")
    email_password = os.getenv("EMAIL_PASSWORD")

    if not all([league_id, my_user_id, gemini_api_key, email_sender, email_recipient, email_password]):
        print("Error: Missing one or more environment variables.")
        return

    # Fetch data from Sleeper
    league = sleeper.get_league(league_id)
    rosters = sleeper.get_rosters(league_id)
    users = sleeper.get_users(league_id)
    matchups = sleeper.get_matchups(league_id, args.week)
    player_data = sleeper.get_player_data()

    # Process data
    user_map = {user['user_id']: user for user in users}
    roster_map = {roster['roster_id']: roster for roster in rosters}

    processed_matchups = []
    for matchup in matchups:
        roster = roster_map.get(matchup['roster_id'])
        if not roster:
            continue

        owner_id = roster.get('owner_id')
        if not owner_id:
            continue

        manager = user_map.get(owner_id)
        if not manager:
            continue

        wins = roster.get('settings', {}).get('wins', 0)
        losses = roster.get('settings', {}).get('losses', 0)
        ties = roster.get('settings', {}).get('ties', 0)

        processed_matchups.append({
            "manager": manager,
            "points": matchup.get('points'),
            "record": f"{wins}-{losses}-{ties}",
            "starters": [player_data.get(p) for p in matchup.get('starters', []) if player_data.get(p)],
            "bench": [player_data.get(p) for p in roster.get('players', []) if p not in matchup.get('starters', []) and player_data.get(p)]
        })

    # Group matchups by matchup_id
    matchups_by_id = {}
    for matchup in matchups:
        roster = roster_map.get(matchup['roster_id'])
        if not roster or not roster.get('owner_id'):
            continue

        manager = user_map.get(roster['owner_id'])
        if not manager:
            continue

        matchup_id = matchup.get('matchup_id')
        if not matchup_id:
            continue

        if matchup_id not in matchups_by_id:
            matchups_by_id[matchup_id] = []

        wins = roster.get('settings', {}).get('wins', 0)
        losses = roster.get('settings', {}).get('losses', 0)
        ties = roster.get('settings', {}).get('ties', 0)

        matchups_by_id[matchup_id].append({
            "manager": manager,
            "points": matchup.get('points'),
            "record": f"{wins}-{losses}-{ties}",
            "starters": [player_data.get(p) for p in matchup.get('starters', []) if player_data.get(p)],
            "bench": [player_data.get(p) for p in roster.get('players', []) if p not in matchup.get('starters', []) and player_data.get(p)]
        })

    prompt_data = []
    if args.type == "review":
        for matchup_id, teams in matchups_by_id.items():
            if len(teams) != 2: continue

            team1, team2 = teams[0], teams[1]

            prompt_data.append({
                "manager1": team1['manager'], "manager2": team2['manager'],
                "manager1_record": team1['record'], "manager2_record": team2['record'],
                "manager1_points": team1['points'], "manager2_points": team2['points'],
                "manager1_top_player": max(team1['starters'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'full_name': 'N/A'}),
                "manager2_top_player": max(team2['starters'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'full_name': 'N/A'}),
                "manager1_best_bench_player": max(team1['bench'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'full_name': 'N/A'}),
                "manager2_best_bench_player": max(team2['bench'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'full_name': 'N/A'}),
                "manager1_top_player_points": max(team1['starters'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'stats': {'pts_ppr': 0}}).get('stats', {}).get('pts_ppr', 0),
                "manager2_top_player_points": max(team2['starters'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'stats': {'pts_ppr': 0}}).get('stats', {}).get('pts_ppr', 0),
                "manager1_best_bench_player_points": max(team1['bench'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'stats': {'pts_ppr': 0}}).get('stats', {}).get('pts_ppr', 0),
                "manager2_best_bench_player_points": max(team2['bench'], key=lambda x: x.get('stats', {}).get('pts_ppr', 0), default={'stats': {'pts_ppr': 0}}).get('stats', {}).get('pts_ppr', 0),
            })
        prompt = REVIEW_PROMPT_TEMPLATE.render(league=league, week=args.week, matchups=prompt_data)
    else: # projection
        for matchup_id, teams in matchups_by_id.items():
            if len(teams) != 2: continue

            team1, team2 = teams[0], teams[1]
            prompt_data.append({
                "manager1": team1['manager'], "manager2": team2['manager'],
                "manager1_record": team1['record'], "manager2_record": team2['record'],
                "manager1_key_player": max(team1['starters'], key=lambda x: x.get('projected_points', 0), default={'full_name': 'N/A'}),
                "manager2_key_player": max(team2['starters'], key=lambda x: x.get('projected_points', 0), default={'full_name': 'N/A'}),
                "manager1_key_player_projection": max(team1['starters'], key=lambda x: x.get('projected_points', 0), default={'projected_points': 0}).get('projected_points', 0),
                "manager2_key_player_projection": max(team2['starters'], key=lambda x: x.get('projected_points', 0), default={'projected_points': 0}).get('projected_points', 0),
            })
        prompt = PROJECTION_PROMPT_TEMPLATE.render(league=league, week=args.week, matchups=prompt_data)

    # Generate summary
    summary = gemini.generate_summary(prompt, gemini_api_key)

    # Send email
    subject = f"{league['name']} - Week {args.week} {args.type.capitalize()}"
    email_client.send_email(email_sender, email_password, email_recipient, subject, summary)

if __name__ == "__main__":
    main()
