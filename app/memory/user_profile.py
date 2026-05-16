import json
from pathlib import Path


PROFILE_PATH = Path(
    "data/user_preferences.json"
)


DEFAULT_PROFILE = {

    "answer_style": "balanced",

    "code_preference": "normal"
}


class UserProfile:

    @staticmethod
    def load():

        if not PROFILE_PATH.exists():

            return DEFAULT_PROFILE

        with open(
            PROFILE_PATH,
            "r"
        ) as f:

            return json.load(f)

    @staticmethod
    def save(profile):

        PROFILE_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            PROFILE_PATH,
            "w"
        ) as f:

            json.dump(
                profile,
                f,
                indent=4
            )

    @staticmethod
    def update_from_query(query):

        profile = UserProfile.load()

        q = query.lower()

        # =========================
        # ANSWER STYLE
        # =========================

        detailed_patterns = [

            "in detail",
            "detailed",
            "deep explanation",
            "comprehensive",
            "explain deeply",
            "step by step"
        ]

        brief_patterns = [

            "brief",
            "short answer",
            "concise",
            "summarize"
        ]

        if any(
            pattern in q
            for pattern in detailed_patterns
        ):

            profile["answer_style"] = "detailed"

        if any(
            pattern in q
            for pattern in brief_patterns
        ):

            profile["answer_style"] = "brief"

        # =========================
        # CODE STYLE
        # =========================

        full_code_patterns = [

            "full code",
            "complete code",
            "entire code",
            "whole code"
        ]

        if any(
            pattern in q
            for pattern in full_code_patterns
        ):

            profile["code_preference"] = "full"

        UserProfile.save(profile)

        return profile