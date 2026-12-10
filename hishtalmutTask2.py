import json
import time
import random
from google import genai

API_KEY = ""
client = genai.Client(api_key=API_KEY)
MODELS_TO_TRY = ["gemini-3.8-flash", "gemini-2.5-flash", "gemini-3.8-flash-lite"]
BACKUP_QUESTIONS = [
    {
        "question": "איזו מדינה זכתה במונדיאל 2022?",
        "options": ["צרפת", "ברזיל", "ארגנטינה", "גרמניה"],
        "correct_index": 2
    },
    {
        "question": "מהו כוכב הלכת הקרוב ביותר לשמש?",
        "options": ["נוגה", "מאדים", "כוכב חמה", "צדק"],
        "correct_index": 2
    },
    {
        "question": "כמה שחקנים יש בקבוצת כדורסל על המגרש בזמן משחק?",
        "options": ["5", "6", "7", "11"],
        "correct_index": 0
    }
]
def welcome():
    print("==========================================")
    print("🎮 ברוכים הבאים למשחק טריוויה! 🎮")
    print("==========================================")
def shuffled_topics():
    topics = [
        "מדע וטכנולוגיה",
        "היסטוריה עולמית",
        "גיאוגרפיה ומדינות",
        "ספורט",
        "קולנוע ומוזיקה",
        "טבע ובעלי חיים",
        "חלל ואסטרונומיה",
        "תרבות כללית",
        "המצאות ותגליות",
        "ספרות ואמנות"
    ]
    random.shuffle(topics)
    return topics
def few_questions():
    while True:
        user_input = input("כמה שאלות תרצו לשחק? (בחרו מספר בין 1 ל-10): ").strip()
        if user_input.isdigit():
            rounds = int(user_input)
            if 1 <= rounds <= 10:
                return rounds
        print("קלט לא תקין! יש להקליד מספר שלם בין 1 ל-10 בלבד.")
def show_loading():
    print()
    loading_text = "טוען שאלה..."
    for char in loading_text:
        print(char, end="", flush=True)
        time.sleep(0.08)
    emojis = [" 🧠", " ⚡", " 🎯"]
    for emoji in emojis:
        print(emoji, end="", flush=True)
        time.sleep(0.3)
    print("\n")
def generate_trivia_question(topic):
    prompt = f"""
    צור שאלת טריוויה מאתגרת ומעניינת בעברית בנושא: {topic}.
     החזר אך ורק אובייקט JSON תקני במבנה הבא:
    {{
        "question": "נוסח השאלה כאן",
        "options": ["אפשרות 1", "אפשרות 2", "אפשרות 3", "אפשרות 4"],
        "correct_index": 0
    }}
    """
    for model_name in MODELS_TO_TRY:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config={"response_mime_type": "application/json"}
                )
                clean_text = response.text.strip()
                return json.loads(clean_text)

            except Exception as e:
                if "503" in str(e) or "UNAVAILABLE" in str(e):
                    time.sleep(2)
                else:
                    break

    print("⚠️ השרתים עמוסים כרגע, טוען שאלת גיבוי מקומית...")
    return random.choice(BACKUP_QUESTIONS)
def display_question(q_data):
    print(q_data["question"].strip())
    for idx, opt in enumerate(q_data["options"], start=1):
        print(f"{idx}. {opt.strip()}")
def get_valid_answer():
     while True:
        user_input = input("\nהקלידו את מספר התשובה הנכונה (1-4): ").strip()
        if user_input.isdigit():
            choice = int(user_input)
            if 1 <= choice <= 4:
                return (choice - 1)
        print("קלט לא תקין! נא להקליד מספר בין 1 ל-4.")
def play_single_round(round_num, total_rounds, topic):
    print(f"\n--- שאלה {round_num} מתוך {total_rounds} | נושא מפתיע: {topic} ---")
    show_loading()
    q_data = generate_trivia_question(topic)
    display_question(q_data)
    user_choice = get_valid_answer()
    correct_idx = q_data["correct_index"]
    correct_answer_text = q_data["options"][correct_idx].strip()
    if user_choice == correct_idx:
        print("✅ כל הכבוד! תשובה נכונה!")
        return True
    else:
        print(f"❌ טעות! התשובה הנכונה היא: {correct_answer_text}")
        return False
def get_final_feedback(score, total_rounds):
    """מחשבת אחוז הצלחה ומחזירה משוב מותאם מתוך מילון (שדרוג 5)."""
    feedback_dict = {
        "low": "לא נורא, כל אלוף התחיל מאיפשהו! שווה לנסות סיבוב נוסף 💪",
        "medium": "כל הכבוד! יש לך ידע כללי מרשים, עוד קצת אימון ותגיע לשלמות 👏",
        "high": "וואו! תוצאה של אלופים! הבינה המלאכותית לא הצליחה להתקיל אותך 🏆"
    }
    percentage = (score / total_rounds) * 100
    if percentage < 50:
        category = "low"
    elif percentage < 80:
        category = "medium"
    else:
        category = "high"
    return percentage, feedback_dict[category]
def print_game_summary(score, total_rounds):
    percentage, final_message = get_final_feedback(score, total_rounds)
    print("\n==========================================")
    print("🏁 המשחק הסתיים! הנה הסיכום שלך: 🏁")
    print(f"צברת {score} נקודות מתוך {total_rounds} ({percentage:.0f}% הצלחה).")
    print(final_message)
    print("==========================================")


def main():
    welcome()
    topics =shuffled_topics()
    total_rounds = few_questions()
    score = 0
    for i in range(total_rounds):
        is_correct = play_single_round(i + 1, total_rounds, topics[i])
        if is_correct:
            score += 1
    print_game_summary(score, total_rounds)

if __name__ == "__main__":
    main()
