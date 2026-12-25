
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

from database import get_connection
from fastapi import HTTPException


GLOBAL_DAILY_LIMIT = int(
    os.getenv("GLOBAL_AI_DAILY_LIMIT", "10")
)

USER_DAILY_LIMIT = int(
    os.getenv("USER_AI_DAILY_LIMIT", "3")
)


# =====================================
# INITIALIZE AI USAGE TABLE
# =====================================

def init_ai_quota():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS ai_usage (
                usage_date DATE NOT NULL,
                scope TEXT NOT NULL,
                usage_count INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (usage_date, scope)
            )
        """)


# =====================================
# RESERVE AI USAGE
# =====================================

def reserve_ai_usage(user_id):

    limits = [
        ("global", GLOBAL_DAILY_LIMIT),
        (f"user:{user_id}", USER_DAILY_LIMIT)
    ]

    with get_connection() as connection:

        for scope, limit in limits:

            if limit <= 0:
                raise HTTPException(
                    status_code=429,
                    detail="AI analysis is currently unavailable."
                )

            result = connection.execute("""
                INSERT INTO ai_usage (
                    usage_date,
                    scope,
                    usage_count
                )
                VALUES (
                    (CURRENT_TIMESTAMP AT TIME ZONE 'UTC')::date,
                    %s,
                    1
                )
                ON CONFLICT (usage_date, scope)
                DO UPDATE SET
                    usage_count = ai_usage.usage_count + 1
                WHERE ai_usage.usage_count < %s
                RETURNING usage_count
            """, (scope, limit)).fetchone()

            if result is None:

                if scope == "global":
                    message = (
                        "Daily website AI limit reached. "
                        "Please try again tomorrow."
                    )
                else:
                    message = (
                        "You have reached your daily analysis limit. "
                        "Please try again tomorrow."
                    )

                raise HTTPException(
                    status_code=429,
                    detail=message
                )
