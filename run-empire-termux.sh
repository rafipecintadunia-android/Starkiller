#!/bin/bash
unset LD_PRELOAD LD_LIBRARY_PATH PYTHONHOME PYTHONPATH
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

/usr/bin/apt update && /usr/bin/apt install -y \
  python3-fastapi python3-uvicorn python3-sqlalchemy python3-jwt \
  python3-passlib python3-bcrypt python3-multipart python3-jinja2 \
  python3-aiofiles python3-yaml python3-requests python3-websocket \
  python3-rich python3-typer python3-httpx python3-pydantic \
  python3-pydantic-core python3-cryptography python3-greenlet \
  python3-prettytable python3-netaddr python3-openssl

if [ ! -d ".venv" ]; then
  /usr/bin/python3 -m venv --system-site-packages .venv
fi

.venv/bin/pip install --no-deps \
  simple-websocket prompt-toolkit wcwidth shellingham markdown-it-py \
  mdurl pygments starlette annotated-doc anyio idna sniffio h11 click \
  typing-extensions wsproto zlib-wrapper netaddr iptools pydispatcher \
  macholib pefile python-socketio python-engineio bidict

.venv/bin/python empire.py server
