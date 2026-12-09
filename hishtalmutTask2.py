import json
from google import genai

client = genai.Client(api_key="")

def trivia_question(topic):
    prompt = f"""
    צור שאלת טריוויה מאתגרת ומעניינת בעברית בנושא: {topic}.
    נוסח השאלה יופיע באופן הבא:
    {{
        "question": "נוסח השאלה כאן",
        "options": ["אפשרות 1", "אפשרות 2", "אפשרות 3", "אפשרות 4"],
        "correct_index": 0
    }}
    כאשר correct_index הוא האינדקס של התשובה הנכונה ברשימה (מספר בין 0 ל-3).
    """
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )
    return json.loads(response.text)

def play_ai_trivia():
    print("ברוכים הבאים למשחק טריוויה מבוסס בינה מלאכותית!")
    topic = input("באיזה נושא תרצו להישאל? (למשל: היסטוריה, מדע, קולנוע, ספורט): ")

    try:
        rounds = int(input("כמה שאלות תרצו לשחק? "))
    except ValueError:
        print("נא להזין מספר תקין.")
        return

    score = 0

    for i in range(1, rounds + 1):
        print(f"\n--- שאלה {i} מתוך {rounds} (מייצר שאלה...) ---")

        try:
            q_data =trivia_question(topic)

            print("\n" + q_data["question"])
            options = q_data["options"]
            for idx, opt in enumerate(options, start=1):
                print(f"{idx}. {opt}")
            user_choice = int(input("\nהקלידו את מספר התשובה הנכונה (1-4): ")) - 1
            correct_idx = q_data["correct_index"]

            if user_choice == correct_idx:
                print("כל הכבוד! תשובה נכונה!")
                score += 1
            else:
                print(f"טעות! התשובה הנכונה היא: {options[correct_idx]}")

        except Exception as e:
            print(f"אירעה שגיאה ביצירת השאלה: {e}")

    print("\n==============================")
    print(f"המשחק הסתיים! צברת {score} נקודות מתוך {rounds}.")
    print("==============================")

play_ai_trivia()
