FROM node:22-trixie-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends blender ffmpeg python3 chromium fonts-liberation ca-certificates && rm -rf /var/lib/apt/lists/*
ENV CHROMIUM=/usr/bin/chromium
WORKDIR /app
COPY plugins/cinematic-animation/skills/cinematic-animation /app/skill
RUN cd /app/skill/assets/web && npm ci --ignore-scripts --no-audit --no-fund
RUN mkdir /work && chown -R node:node /work /app/skill
USER node
WORKDIR /work
ENTRYPOINT ["python3","/app/skill/scripts/render.py"]
CMD ["doctor"]
