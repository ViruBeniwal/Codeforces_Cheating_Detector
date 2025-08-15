import requests
from collections import defaultdict

class CheaterDetector:
    """
    A class to detect suspicious activity on a Codeforces user account.
    It checks for:
    1. Contests with multiple "SKIPPED" submissions on unique problems.
    2. Unusually large rating jumps based on defined rules.
    """
    API_BASE_URL = "https://codeforces.com/api/"

    def __init__(self, user_handle: str):
        """
        Initializes the detector with a specific user handle.

        Args:
            user_handle (str): The Codeforces handle of the user to check.
        """
        if not user_handle:
            raise ValueError("User handle cannot be empty.")
        self.user_handle = user_handle
        self.skipped_contests = []
        self.suspicious_jumps = []

    def _fetch_submissions(self):
        """
        Fetches all submissions for the user from the Codeforces API.

        Returns:
            list: A list of submission objects, or None if an error occurs.
        """
        method_name = "user.status"
        url = f"{self.API_BASE_URL}{method_name}"
        params = {"handle": self.user_handle}

        print(f"Fetching submission data for '{self.user_handle}'...")
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if data.get("status") == "OK":
                print("Successfully fetched submission data.")
                return data.get("result", [])
            else:
                print(f"Error from Codeforces API (Submissions): {data.get('comment', 'No comment')}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"An error occurred during the API request: {e}")
            return None
        except ValueError:
            print("Failed to decode JSON from the response.")
            return None

    def _fetch_rating_history(self):
        """
        Fetches the rating change history for the user from the Codeforces API.

        Returns:
            list: A list of rating change objects, or None if an error occurs.
        """
        method_name = "user.rating"
        url = f"{self.API_BASE_URL}{method_name}"
        params = {"handle": self.user_handle}

        print(f"Fetching rating history for '{self.user_handle}'...")
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            data = response.json()

            if data.get("status") == "OK":
                print("Successfully fetched rating history.")
                return data.get("result", [])
            else:
                print(f"Error from Codeforces API (Rating): {data.get('comment', 'No comment')}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"An error occurred during the API request: {e}")
            return None
        except ValueError:
            print("Failed to decode JSON from the response.")
            return None

    def analyze_skipped_submissions(self, skipped_threshold: int = 3):
        """
        Analyzes the user's submissions to find contests with multiple
        skipped verdicts on unique problems.

        Args:
            skipped_threshold (int): The number of unique skipped problems in a single
                                     contest required to flag it. Defaults to 2.
        """
        submissions = self._fetch_submissions()
        if submissions is None:
            return

        contests = defaultdict(list)
        for sub in submissions:
            if sub.get("contestId"):
                contests[sub["contestId"]].append(sub)

        print(f"Analyzing {len(contests)} participated contests for skipped submissions...")
        for contest_id, contest_submissions in contests.items():
            # Use a set to store the indices of unique problems that were skipped
            skipped_problems = set()
            for sub in contest_submissions:
                if sub.get("verdict") == "SKIPPED":
                    problem_index = sub.get("problem", {}).get("index")
                    if problem_index:
                        skipped_problems.add(problem_index)
            
            # The count is the number of unique problems that were skipped
            skipped_count = len(skipped_problems)
            
            if skipped_count >= skipped_threshold:
                contest_name = contest_submissions[0].get("contest", {}).get("name", "N/A")
                self.skipped_contests.append({
                    "id": contest_id, "name": contest_name, "skipped_count": skipped_count
                })
        print("Submission analysis complete.")

    def analyze_rating_jumps(self):
        """
        Analyzes the user's rating history for suspicious jumps based on
        pre-defined rules.
        """
        rating_history = self._fetch_rating_history()
        if rating_history is None:
            return

        print("Analyzing rating history for suspicious jumps...")
        for contest in rating_history:
            old_rating = contest.get("oldRating", 0)
            new_rating = contest.get("newRating", 0)
            rating_change = new_rating - old_rating
            flagged_reason = None

            # Rule 1: Jump of 500+ when rating is > 800
            if old_rating > 800 and rating_change >= 500:
                flagged_reason = f"Jump of +{rating_change} from {old_rating} (>800)"
            # Rule 2: Jump of 200+ when rating is > 1200
            elif old_rating > 1200 and rating_change >= 200:
                flagged_reason = f"Jump of +{rating_change} from {old_rating} (>1200)"
            
            if flagged_reason:
                self.suspicious_jumps.append({
                    "id": contest.get("contestId"), "name": contest.get("contestName"),
                    "old_rating": old_rating, "new_rating": new_rating,
                    "jump": rating_change, "reason": flagged_reason
                })
        print("Rating analysis complete.")

    def report(self):
        """
        Prints a comprehensive report of all analysis results.
        """
        print("\n--- Comprehensive Analysis Report ---")
        
        # Section 1: Skipped Contests Report
        if not self.skipped_contests:
            print(f"✅ No contests with multiple skipped submissions found for '{self.user_handle}'.")
        else:
            print(f"🚨 Found {len(self.skipped_contests)} contest(s) with skipped submissions for '{self.user_handle}':")
            for contest in self.skipped_contests:
                print(f"  - Contest: {contest['name']} (ID: {contest['id']})")
                print(f"    Unique Skipped Problems: {contest['skipped_count']}")
        
        print("\n-------------------------------------\n")

        # Section 2: Suspicious Rating Jumps Report
        if not self.suspicious_jumps:
            print(f"✅ No suspicious rating jumps found for '{self.user_handle}'.")
        else:
            print(f"🚨 Found {len(self.suspicious_jumps)} suspicious rating jump(s) for '{self.user_handle}':")
            for jump in self.suspicious_jumps:
                print(f"  - Contest: {jump['name']} (ID: {jump['id']})")
                print(f"    Jump: {jump['old_rating']} -> {jump['new_rating']} (+{jump['jump']})")
                print(f"    Reason: {jump['reason']}")
        print("\n-------------------------------------\n")


if __name__ == '__main__':
    # --- Example Usage ---
    # Replace with a handle you want to check.
    
    user_to_check = "Karthik1812" # A famous, legitimate user
    detector = CheaterDetector(user_to_check)
    
    # Run both analyses
    detector.analyze_skipped_submissions()
    detector.analyze_rating_jumps()

    # Print the combined report
    detector.report()

    # Example of a user who had a large rating jump early in their career
    # This might get flagged by the rules
    # print("\n--- Checking another user ---")
    # user_to_check_2 = "neal"
    # detector_2 = CheaterDetector(user_to_check_2)
    # detector_2.analyze_skipped_submissions()
    # detector_2.analyze_rating_jumps()
    # detector_2.report()
