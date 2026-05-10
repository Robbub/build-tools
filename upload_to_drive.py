#!/usr/bin/env python3

import argparse
import os
import sys
from pathlib import Path
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/drive.file"]
SCRIPT_DIR = Path(__file__).resolve().parent
CREDENTIALS_PATH = SCRIPT_DIR / "credentials.json"
TOKEN_PATH = SCRIPT_DIR / "token.json"


def authenticate():
    """
    OAuth desktop-app flow.
    The first run opens a browser so the user can sign in.
    A token is saved locally and reused on later runs.
    """
    creds = None

    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not CREDENTIALS_PATH.exists():
                print(
                    f"❌ Missing {CREDENTIALS_PATH.name} in {SCRIPT_DIR}",
                    file=sys.stderr,
                )
                sys.exit(1)

            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH), SCOPES
            )
            creds = flow.run_local_server(port=0)

        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")

    return build("drive", "v3", credentials=creds)


def upload_apk(service, apk_path: str, folder_id: Optional[str]) -> dict:
    apk_file = Path(apk_path)

    if not apk_file.exists():
        print(f"❌ APK not found: {apk_file}", file=sys.stderr)
        sys.exit(1)

    metadata = {"name": apk_file.name}
    if folder_id:
        metadata["parents"] = [folder_id]

    media = MediaFileUpload(
        str(apk_file),
        mimetype="application/vnd.android.package-archive",
        resumable=True,
    )

    created = (
        service.files()
        .create(
            body=metadata,
            media_body=media,
            fields="id, name, webViewLink",
        )
        .execute()
    )

    # Make the uploaded APK readable by anyone with the link.
    service.permissions().create(
        fileId=created["id"],
        body={"type": "anyone", "role": "reader"},
    ).execute()

    return created


def main():
    parser = argparse.ArgumentParser(description="Upload an APK to Google Drive.")
    parser.add_argument("apk_path", help="Path to the APK file")
    args = parser.parse_args()

    # Put your shared folder ID here or export it as DRIVE_FOLDER_ID.
    folder_id = "17Y5eZLHceu5FK5JQmT0yaLLKkxjQSMUy"

    service = authenticate()
    result = upload_apk(service, args.apk_path, folder_id)

    file_id = result["id"]
    direct_download = f"https://drive.google.com/uc?export=download&id={file_id}"

    print("✅ Upload complete")
    print(f"File name: {result['name']}")
    print(f"File ID: {file_id}")
    print(f"Drive view link: {result['webViewLink']}")
    print(f"Direct download link: {direct_download}")


if __name__ == "__main__":
    main()