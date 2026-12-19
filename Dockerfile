FROM python:3.12-slim
WORKDIR /app
ENV HOST=0.0.0.0 PYTHONDONTWRITEBYTECODE=1
COPY app.py engine.py ./
COPY static static
COPY prompts prompts
COPY references references
RUN mkdir data && chown 10001:10001 data
USER 10001:10001
EXPOSE 8785
HEALTHCHECK --interval=15s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8785/health')"
CMD ["python","app.py"]
