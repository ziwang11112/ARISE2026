import os
import re
import pandas as pd

def extract_score_info(score_file_path):
    with open(score_file_path, "r") as f:
        lines = f.readlines()
        scores = []
        for line in lines:
            match = re.search(r'Round\s+(\d+):\s+([0-9.]+)', line)
            if match:
                round_num = int(match.group(1))
                score = float(match.group(2))
                scores.append((round_num, score))
        if not scores:
            return None
        scores.sort()
        initial_score = scores[0][1]
        final_score = scores[-1][1]
        num_rounds = scores[-1][0] - scores[0][0]
        avg_improve = (final_score - initial_score) / num_rounds if num_rounds > 0 else 0
        return initial_score, final_score, avg_improve

# Scan all subfolders and collect data
base_path = "/home/zwang/agentic628/4.1mini"
results = []

for root, dirs, files in os.walk(base_path):
    if "total_score.txt" in files:
        # Extract the *parent* folder before review_output
        parts = os.path.normpath(root).split(os.sep)
        if len(parts) >= 2 and parts[-1] == "review_output":
            parent_folder = parts[-2]
        else:
            parent_folder = parts[-1]
        score_path = os.path.join(root, "total_score.txt")
        result = extract_score_info(score_path)
        if result:
            initial, final, avg = result
            # Normalize all scores by dividing by 3 (number of reviewers)
            results.append({
                "Folder": parent_folder,
                "Initial Score": round(initial / 3, 2),
                "Final Score": round(final / 3, 2),
                "Avg Improvement per Round": round(avg / 3, 2)
            })

# Display the results
df = pd.DataFrame(results)
df = df.sort_values(by="Final Score", ascending=False)

# Compute and append the average row
avg_row = {
    "Folder": "Average",
    "Initial Score": round(df["Initial Score"].mean(), 2),
    "Final Score": round(df["Final Score"].mean(), 2),
    "Avg Improvement per Round": round(df["Avg Improvement per Round"].mean(), 2)
}
df = pd.concat([df, pd.DataFrame([avg_row])], ignore_index=True)

print(df.to_string(index=False))
df.to_csv("4.1mini_score_summary_per_reviewer.csv", index=False)
