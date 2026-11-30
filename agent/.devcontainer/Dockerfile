FROM mcr.microsoft.com/devcontainers/cpp:3-debian13

ARG REINSTALL_CMAKE_VERSION_FROM_SOURCE="3.22.2"

# Optionally install the cmake for vcpkg
COPY ./reinstall-cmake.sh /tmp/

RUN sed -i 's/\r$//' /tmp/reinstall-cmake.sh \
    && if [ "${REINSTALL_CMAKE_VERSION_FROM_SOURCE}" != "none" ]; then \
        chmod +x /tmp/reinstall-cmake.sh && /tmp/reinstall-cmake.sh ${REINSTALL_CMAKE_VERSION_FROM_SOURCE}; \
    fi \
    && rm -f /tmp/reinstall-cmake.sh

# Paquets système Python (pybind11, tkinter, venv), compression et polices
RUN apt-get update && export DEBIAN_FRONTEND=noninteractive \
    && apt-get -y install --no-install-recommends \
        ca-certificates \
        curl \
        git \
        python3-pybind11 \
        pybind11-dev \
        python3-tk \
        python3-venv \
        xvfb \
        x11vnc \
        novnc \
        websockify \
        openbox \
        x11-utils \
        scrot \
        zstd \
        fonts-noto-color-emoji \
        fonts-noto-core \
        fonts-dejavu-core \
        fonts-noto-extra \
    && rm -rf /var/lib/apt/lists/*

# Installation d'Ollama (CLI / serveur local)
RUN curl -fsSL https://ollama.com/install.sh | sh

# Installation d'OpenCode
RUN curl -fsSL https://opencode.ai/install | bash

# S'assurer que le PATH inclut les binaires utilisateur (ex. opencode)
ENV PATH="/root/.opencode/bin:/home/vscode/.opencode/bin:${PATH}"