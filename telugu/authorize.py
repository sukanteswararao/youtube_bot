"""Generate a new authorized-user JSON outside the checkout. Never prints the token."""
from pathlib import Path
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

if __name__ == '__main__':
    root=Path(__file__).resolve().parents[1]
    source=Path(sys.argv[1]).resolve()
    dest=Path.home()/'youtube-telugu-authorized.json'
    if root in source.parents or dest.exists():
        raise SystemExit('Use a fresh desktop OAuth client file outside this project. Keep prior exports separate.')
    flow=InstalledAppFlow.from_client_secrets_file(str(source),[
        'https://www.googleapis.com/auth/youtube.upload',
        'https://www.googleapis.com/auth/youtube.readonly'])
    creds=flow.run_local_server(port=0,prompt='consent',access_type='offline')
    if not creds.refresh_token:
        raise SystemExit('Missing offline permission')
    with dest.open('x',encoding='utf8') as handle:
        handle.write(creds.to_json())
    print('Keep private. Use as YOUTUBE_TOKEN_JSON in Actions secrets:',dest)
