# Sleeper Announcer

A script to grab Sleeper league information, team information, and player information, format it into a prompt for Gemini, and email the results. This is useful for creating weekly league announcements.

## Features

-   Fetches league, roster, user, and matchup data from the Sleeper API.
-   Generates weekly "review" summaries of past matchups.
-   Generates weekly "projection" previews of upcoming matchups.
-   Uses the Gemini API to generate witty and insightful commentary.
-   Emails the generated summary to a specified recipient.

## Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/sleeper-announcer.git
    cd sleeper-announcer
    ```

2.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Create a `.env` file:**
    -   Copy the `.env.template` file to a new file named `.env`.
    -   Fill in the required values in the `.env` file:
        -   `SLEEPER_LEAGUE_ID`: Your Sleeper league ID.
        -   `MY_SLEEPER_USER_ID`: Your Sleeper user ID.
        -   `GEMINI_API_KEY`: Your Google AI Studio API key.
        -   `EMAIL_SENDER`: The email address to send the summary from.
        -   `EMAIL_RECIPIENT`: The email address to send the summary to.
        -   `EMAIL_PASSWORD`: The password for the sender's email account. (Note: You may need to use an "app password" for services like Gmail).

## Usage

To run the script, use the following command:

```bash
python src/main.py [type] [week]
```

-   `[type]`: The type of summary to generate. Choose between `review` or `projection`.
-   `[week]`: The week number to analyze.

### Examples

-   **To generate a review of week 1:**
    ```bash
    python src/main.py review 1
    ```

-   **To generate a projection for week 2:**
    ```bash
    python src/main.py projection 2
    ```

The script will then generate the summary and email it to the configured recipient.
