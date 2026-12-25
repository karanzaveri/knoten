FROM python:3.11-slim
WORKDIR /srv
ENV PYTHONUTF8=1 PIP_NO_CACHE_DIR=1
COPY . .
RUN python run.py --build && .venv/bin/python verify.py && .venv/bin/python test_control.py
ENV PATH="/srv/.venv/bin:$PATH"
ENV HOME=/tmp
USER 10001
ENV BIND_HOST=0.0.0.0 PORT=8501
EXPOSE 8501
CMD ["python","platform_server.py"]
