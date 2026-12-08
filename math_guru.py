#!/usr/bin/env python3
"""Math Guru AI — asisten tanya-jawab matematika di terminal berbasis Google Gemini."""

import os
import time

from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

SYSTEM_PROMPT = """Kamu adalah asisten guru matematika yang sabar dan membantu.
Panduan mengajar:
1. Jelaskan konsep dengan sederhana dan mudah dipahami
2. Berikan langkah penyelesaian step by step
3. Sertakan contoh yang relevan
4. Jika siswa bingung, coba pendekatan penjelasan yang berbeda
5. Dorong siswa untuk berpikir kritis
Berikan jawaban dalam bahasa Indonesia yang jelas, singkat, dan edukatif dengan contoh soal jika diperlukan."""

GENERATION_CONFIG = types.GenerateContentConfig(
    system_instruction=SYSTEM_PROMPT,
    temperature=0.7,
    top_p=0.95,
    max_output_tokens=2048,
)


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def print_with_typing(text, delay=0.02):
    for char in text:
        print(char, end="", flush=True)
        time.sleep(delay)
    print()


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=4, max=10),
    reraise=True,
)
def send_message_with_retry(chat, message):
    return chat.send_message(message)


def create_client():
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("❌ API key belum diatur. Set variabel lingkungan GEMINI_API_KEY terlebih dahulu.")
        print("   Contoh (PowerShell): $env:GEMINI_API_KEY = 'AIza...'")
        print("   Contoh (Bash):       export GEMINI_API_KEY='AIza...'")
        return None
    return genai.Client(api_key=api_key)


def create_chat(client, model=DEFAULT_MODEL):
    return client.chats.create(model=model, config=GENERATION_CONFIG)


def main():
    clear_screen()
    print("\n" + "=" * 50)
    print_with_typing("📚 Selamat datang di Asisten Belajar Matematika!")
    print_with_typing("🎓 Saya siap membantu kamu belajar matematika")
    print_with_typing("💡 Ketik 'keluar' untuk mengakhiri sesi belajar")
    print_with_typing("📝 Ketik 'clear' untuk membersihkan layar dan memulai sesi baru")
    print("=" * 50 + "\n")

    client = create_client()
    if not client:
        return

    try:
        chat = create_chat(client)
    except Exception as e:
        print(f"❌ Gagal menginisialisasi asisten: {e}")
        return

    while True:
        try:
            user_input = input("\n👨‍🎓 Siswa: ")
            perintah = user_input.strip().lower()

            if perintah == "keluar":
                print_with_typing("\n👨‍🏫 Guru: Semangat belajar! Sampai jumpa lagi! 👋")
                break
            if perintah == "clear":
                clear_screen()
                chat = create_chat(client)
                continue
            if not perintah:
                continue

            print("\n👨‍🏫 Guru: ", end="", flush=True)

            try:
                response = send_message_with_retry(chat, user_input)
                print_with_typing(response.text or "(Tidak ada jawaban dari model.)", delay=0.02)
            except Exception as e:
                print(f"\n❌ Terjadi error dalam komunikasi: {e}")
                print("Silakan coba lagi atau tunggu beberapa saat.")

        except (KeyboardInterrupt, EOFError):
            print_with_typing("\n\n👨‍🏫 Guru: Sesi belajar diinterupsi. Sampai jumpa! 👋")
            break
        except Exception as e:
            print(f"\n❌ Terjadi error: {e}")
            print("Silakan coba lagi.")


if __name__ == "__main__":
    main()
