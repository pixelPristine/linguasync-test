import requests
import os
import time
import json

from google.cloud import translate_v2 as translate
import os
from google.oauth2 import service_account

from moviepy.editor import VideoFileClip

def upload_file(api_key, file_path):
    upload_endpoint = "https://api.assemblyai.com/v2/upload"
    headers = {
        "authorization": api_key
    }

    with open(file_path, "rb") as f:
        response = requests.post(upload_endpoint, headers=headers, data=f)

    if response.status_code == 200:
        return response.json()['upload_url']
    else:
        raise Exception(f"Upload failed: {response.text}")

def transcribe_audio(api_key, audio_url):
    transcript_endpoint = "https://api.assemblyai.com/v2/transcript"
    headers = {
        "authorization": api_key,
        "content-type": "application/json"
    }

    data = {
        "audio_url": audio_url,
        "speaker_labels": True
    }

    response = requests.post(transcript_endpoint, json=data, headers=headers)

    if response.status_code == 200:
        return response.json()['id']
    else:
        raise Exception(f"Transcription request failed: {response.text}")

def check_transcription_result(api_key, transcript_id):
    endpoint = f"https://api.assemblyai.com/v2/transcript/{transcript_id}"
    headers = {
        "authorization": api_key
    }

    while True:
        response = requests.get(endpoint, headers=headers)
        result = response.json()

        if result['status'] == 'completed':
            return result
        elif result['status'] == 'error':
            raise Exception(f"Transcription failed: {result}")

        time.sleep(3)

def format_transcript(transcription_result):
    """
    Return plain transcript text (no speaker labels)
    """
    return ' '.join([utt.get('text', '') for utt in transcription_result.get('utterances', [])])

def transcribe_video(api_key, video_path, output_json=False):
    try:
        upload_url = upload_file(api_key, video_path)
        transcript_id = transcribe_audio(api_key, upload_url)
        transcription_result = check_transcription_result(api_key, transcript_id)
        formatted_transcript = format_transcript(transcription_result)

        if output_json:
            with open(r'content\fyp_storage\transcription_result.json', 'w') as f:
                json.dump(transcription_result, f, indent=2)

        return formatted_transcript, transcription_result

    except Exception as e:
        print(f"An error occurred: {e}")
        return None, None

def transcription(vid_p = r"content\fyp_storage\vid2.mp4"):
    API_KEY = "41542c3055da4775a9de3eab6ae4da55"
    VIDEO_PATH = vid_p

    formatted_transcript, full_result = transcribe_video(API_KEY, VIDEO_PATH, output_json=True)

    if formatted_transcript:
        with open(r"content\fyp_storage\transcript_text_only.txt", "w") as f:
            f.write(formatted_transcript)
        print("Transcription (text only) complete!")

        if full_result:
            print(f"Total Speakers Detected: {len(set(utt.get('speaker') for utt in full_result.get('utterances', [])))}")






class TranslationService:
    def __init__(self, credentials_path=None):
        """
        Initialize Google Cloud Translation service with explicit credentials

        Args:
            credentials_path (str): Path to the service account JSON key file
        """
        if not credentials_path:
            credentials_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')

        if credentials_path and os.path.exists(credentials_path):
            credentials = service_account.Credentials.from_service_account_file(
                credentials_path,
                scopes=['https://www.googleapis.com/auth/cloud-translation']
            )
            self.client = translate.Client(credentials=credentials)
        else:
            self.client = translate.Client()

    def translate_text(self, text, target_language='ur', source_language='en'):
        """
        Translate text using Google Cloud Translation API

        Args:
            text (str): Text to translate
            target_language (str): Target language code (default: Urdu)
            source_language (str): Source language code (default: English)

        Returns:
            str: Translated text
        """
        try:
            result = self.client.translate(
                text,
                target_language=target_language,
                source_language=source_language
            )
            return result['translatedText']
        except Exception as e:
            print(f"Translation error: {e}")
            return text

def translate_transcript(input_file, output_file, credentials_path=None):
    """
    Translate a transcript file to Urdu

    Args:
        input_file (str): Path to input transcript file
        output_file (str): Path to output translated transcript file
        credentials_path (str): Optional path to service account JSON key file
    """
    translator = TranslationService(credentials_path)

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            transcript = f.read()
    except FileNotFoundError:
        print(f"Input file {input_file} not found.")
        return

    translated_transcript = translator.translate_text(transcript)

    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(translated_transcript)
        print(f"Transcript translated and saved to {output_file}")
    except Exception as e:
        print(f"Error writing translated transcript: {e}")

def translation(inp_f = r'content\fyp_storage\transcript_with_speakers.txt'):
    CREDENTIALS_PATH = r'content\fyp-translation-343ed05af2bb.json'

    translate_transcript(
        input_file=inp_f,
        output_file=r'content\fyp_storage\transcript_urdu.txt',
        credentials_path=CREDENTIALS_PATH
    )




def mp4_to_wav(mp4_path, wav_path):
    try:
        video = VideoFileClip(mp4_path)
        audio = video.audio
        audio.write_audiofile(wav_path)
        print(f"Conversion complete: {wav_path}")
    except Exception as e:
        print(f"Error: {e}")


transcription(r"content\fyp_storage\video.mp4")

translation(r"content\fyp_storage\transcript_text_only.txt")

mp4_file = r"content\fyp_storage\video.mp4"
wav_file = r"content\fyp_storage\original_audio.wav"
mp4_to_wav(mp4_file, wav_file)