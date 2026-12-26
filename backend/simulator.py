import asyncio
import random

from backend.ai_features import generate_commentary


# Australian bowling lineup
bowlers = [
    {
        "name": "Pat Cummins",
        "balls": 0,
        "runs": 0,
        "wickets": 0
    },
    {
        "name": "Mitchell Starc",
        "balls": 0,
        "runs": 0,
        "wickets": 0
    },
    {
        "name": "Josh Hazlewood",
        "balls": 0,
        "runs": 0,
        "wickets": 0
    },
    {
        "name": "Adam Zampa",
        "balls": 0,
        "runs": 0,
        "wickets": 0
    },
    {
        "name": "Glenn Maxwell",
        "balls": 0,
        "runs": 0,
        "wickets": 0
    }
]


# Match score
score = {
    "team": "India",
    "runs": 120,
    "wickets": 3,
    "overs": 10,
    "balls": 0,
    "run_rate": 12.0,
    "status": "LIVE",
    "last_ball": "Match started",
    "history": [],

    "opponent": {
        "team": "Australia",
        "runs": 178,
        "wickets": 6,
        "overs": "20.0",
        "target": 179
    },

    "batting": [
        {
            "name": "Virat Kohli",
            "runs": 45,
            "balls": 28,
            "fours": 4,
            "sixes": 2,
            "out": True
        },
        {
            "name": "Rohit Sharma",
            "runs": 25,
            "balls": 12,
            "fours": 3,
            "sixes": 1,
            "out": True
        },
        {
            "name": "Shubman Gill",
            "runs": 20,
            "balls": 15,
            "fours": 2,
            "sixes": 0,
            "out": True
        },
        {
            "name": "KL Rahul",
            "runs": 20,
            "balls": 15,
            "fours": 2,
            "sixes": 0,
            "out": False
        },
        {
            "name": "Hardik Pandya",
            "runs": 10,
            "balls": 5,
            "fours": 0,
            "sixes": 1,
            "out": False
        }
    ],

    "next_batsmen": [
        "Ravindra Jadeja",
        "Axar Patel",
        "Rishabh Pant",
        "Jasprit Bumrah"
    ],

    "striker": 3,
    "bowling": bowlers
}


def get_ball_outcome():

    outcomes = [
        ("DOT", 0, 0),
        ("SINGLE", 1, 0),
        ("DOUBLE", 2, 0),
        ("THREE", 3, 0),
        ("FOUR", 4, 0),
        ("SIX", 6, 0),
        ("WICKET", 0, 1)
    ]

    weights = [30, 30, 12, 3, 15, 7, 3]

    return random.choices(
        outcomes,
        weights=weights,
        k=1
    )[0]


def get_bowler():

    available = [
        bowler for bowler in bowlers
        if bowler["balls"] < 24
    ]

    if not available:
        return None

    current_over = score["overs"]

    # Keep the same bowler throughout an over
    if score["balls"] == 0:
        choices = [
            b for b in available
            if b["name"] != score.get("last_bowler")
        ]

        if choices:
            score["current_bowler"] = random.choice(choices)

    return score.get("current_bowler")


def format_bowler(bowler):

    completed_overs = bowler["balls"] // 6
    remaining_balls = bowler["balls"] % 6

    overs = f"{completed_overs}.{remaining_balls}"

    economy = (
        round(bowler["runs"] / (bowler["balls"] / 6), 2)
        if bowler["balls"] > 0
        else 0
    )

    return {
        "name": bowler["name"],
        "overs": overs,
        "balls": bowler["balls"],
        "runs": bowler["runs"],
        "wickets": bowler["wickets"],
        "economy": economy
    }


async def update_score():

    while True:

        await asyncio.sleep(3)

        if score["wickets"] >= 10 or score["overs"] >= 20:
            score["status"] = "COMPLETED"
            continue

        outcome, runs, wicket = get_ball_outcome()

        bowler = get_bowler()

        if bowler is None:
            score["status"] = "COMPLETED"
            continue

        current_over = score["overs"]
        current_ball = score["balls"] + 1

        # Update team score
        score["runs"] += runs
        score["wickets"] += wicket

        # Update bowler statistics
        bowler["balls"] += 1
        bowler["runs"] += runs

        # Bowler receives credit for a simulated wicket
        if wicket:
            bowler["wickets"] += 1

        # Update batsman statistics
        striker_index = score["striker"]

        if striker_index >= 0 and striker_index < len(score["batting"]):
            batsman = score["batting"][striker_index]

            batsman["balls"] += 1
            batsman["runs"] += runs

            if runs == 4:
                batsman["fours"] += 1

            elif runs == 6:
                batsman["sixes"] += 1

            if wicket:
                batsman["out"] = True

                remaining = [
                    i for i, player in enumerate(score["batting"])
                    if not player["out"]
                ]

                if remaining:
                    score["striker"] = remaining[0]
                else:
                    score["striker"] = -1

        # Generate AI commentary
        commentary = await asyncio.to_thread(
            generate_commentary,
            outcome,
            runs,
            wicket,
            score.copy()
        )

        ball_info = {
            "over": f"{current_over}.{current_ball}",
            "outcome": outcome,
            "runs": runs,
            "wicket": wicket,
            "bowler": bowler["name"],
            "commentary": commentary
        }

        score["last_ball"] = commentary
        score["history"].append(ball_info)

        # Update ball count
        score["balls"] += 1

        if score["balls"] == 6:

            score["balls"] = 0
            score["overs"] += 1

            score["last_bowler"] = bowler["name"]

            # Change strike at the end of the over
            if score["striker"] >= 0:
                score["striker"] = (
                    score["striker"] + 1
                ) % len(score["batting"])

                if score["batting"][score["striker"]]["out"]:
                    remaining = [
                        i for i, player in enumerate(score["batting"])
                        if not player["out"]
                    ]

                    score["striker"] = remaining[0] if remaining else -1

        # Calculate run rate
        total_overs = score["overs"] + score["balls"] / 6

        if total_overs > 0:
            score["run_rate"] = round(
                score["runs"] / total_overs, 2
            )

        # Update bowling figures
        score["bowling"] = [
            format_bowler(b) for b in bowlers
        ]

        if score["wickets"] >= 10 or score["overs"] >= 20:
            score["status"] = "COMPLETED"


def get_live_score():

    score["bowling"] = [
        format_bowler(b) for b in bowlers
    ]

    return score