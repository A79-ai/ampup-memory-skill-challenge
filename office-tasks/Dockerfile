FROM python:3.12-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76
RUN pip install --no-cache-dir pandas==2.2.3 numpy==2.2.6 openpyxl==3.1.5 python-docx==1.1.2 pypdf==5.1.0 PyYAML==6.0.2 pytest==8.3.5 pytest-json-report==1.5.0 \
 && mkdir -p /logs/verifier
WORKDIR /root/task
