import requests

BASE_URL = "https://api.sleeper.app/v1"

def get_league(league_id):
    """Fetches league data."""
    response = requests.get(f"{BASE_URL}/league/{league_id}")
    response.raise_for_status()
    return response.json()

def get_rosters(league_id):
    """Fetches all rosters in a league."""
    response = requests.get(f"{BASE_URL}/league/{league_id}/rosters")
    response.raise_for_status()
    return response.json()

def get_users(league_id):
    """Fetches all users in a league."""
    response = requests.get(f"{BASE_URL}/league/{league_id}/users")
    response.raise_for_status()
    return response.json()

def get_matchups(league_id, week):
    """Fetches all matchups for a given week."""
    response = requests.get(f"{BASE_URL}/league/{league_id}/matchups/{week}")
    response.raise_for_status()
    return response.json()

def get_player_data():
    """Fetches all player data from the Sleeper API."""
    response = requests.get(f"{BASE_URL}/players/nfl")
    response.raise_for_status()
    return response.json()
