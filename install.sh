#!/usr/bin/env bash
# Provision ROS packages from signed repositories, then build without sudo.
set -eo pipefail
cd "$(dirname "$0")"
KIT="$(pwd -P)"
source /etc/os-release
[[ "$ID" == ubuntu && "$VERSION_ID" == 22.04 && "$(uname -m)" == x86_64 ]] || { echo "Requires Ubuntu 22.04 amd64" >&2; exit 1; }
[[ "$KIT" != *[[:space:]]* && "$KIT" != *:* ]] || { echo 'Unpack in a path without spaces or colons.' >&2; exit 1; }
export LANG=C.UTF-8 LC_ALL=C.UTF-8 PYTHONNOUSERSITE=1
export PATH=/usr/bin:/bin:/usr/sbin:/sbin:/usr/local/bin:$PATH
unset PYTHONPATH PYTHONHOME VIRTUAL_ENV AMENT_PREFIX_PATH COLCON_PREFIX_PATH CMAKE_PREFIX_PATH
if [[ $# == 0 ]]; then
  sudo_cmd=()
  if (( EUID )); then sudo_cmd=(sudo); fi
  if ! command -v curl >/dev/null || [[ ! -f /etc/ssl/certs/ca-certificates.crt ]]; then
      "${sudo_cmd[@]}" apt-get update
      "${sudo_cmd[@]}" env DEBIAN_FRONTEND=noninteractive apt-get -y install curl ca-certificates
  fi
  stage="$(mktemp -d)"
  trap 'rm -rf -- "$stage"' EXIT
  chmod 755 "$stage"
  mkdir -p .deps
  if [[ ! -f .deps/ros.key ]]; then
      curl -fsSL --proto '=https' --proto-redir '=https' --retry 3 --connect-timeout 20 --max-time 120 \
           https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o "$stage/ros.gpg"
  else
      cp .deps/ros.key "$stage/ros.gpg"
  fi
  echo "4a91c49af0d6f0016108b93698782b596c27ccd836937e18e0e36c3347dc602f  $stage/ros.gpg" | sha256sum -c -
  cp "$stage/ros.gpg" .deps/ros.key
  ubuntu="${ARENA_UBUNTU_MIRROR:-https://archive.ubuntu.com/ubuntu}"
  ros="${ARENA_ROS_MIRROR:-https://mirrors.tuna.tsinghua.edu.cn/ros2/ubuntu}"
  for url in "$ubuntu" "$ros"; do
      [[ "$url" =~ ^https?://[a-zA-Z0-9./_-]+$ ]] || { echo "Invalid APT URL $url" >&2; exit 1; }
  done
  for suite in jammy jammy-updates jammy-security; do
      echo "deb [arch=amd64 signed-by=/usr/share/keyrings/ubuntu-archive-keyring.gpg] $ubuntu $suite main universe"
  done > "$stage/sources.list"
  echo "deb [arch=amd64 signed-by=$stage/ros.gpg] $ros jammy main" >> "$stage/sources.list"
  chmod 644 "$stage/ros.gpg" "$stage/sources.list"
  apt=("${sudo_cmd[@]}" env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a apt-get -o "Dir::Etc::SourceList=$stage/sources.list" -o Dir::Etc::SourceParts=-
       -o Acquire::Languages=none -o Acquire::Retries=3 -o Acquire::https::Timeout=45 -o APT::Update::Error-Mode=any
       -o DPkg::Lock::Timeout=60 -o APT::Get::List-Cleanup=0)
  mapfile -t packages < runtime/packages.txt
  "${apt[@]}" update
  "${apt[@]}" -y --no-install-recommends --no-remove install "${packages[@]}"
elif [[ $# != 1 || "$1" != --build-only ]]; then
  echo "Usage: bash install.sh [--build-only]" >&2
  exit 2
fi
/usr/bin/python3 runtime/fetch.py
source /opt/ros/humble/setup.bash
export CMAKE_BUILD_PARALLEL_LEVEL="${ARENA_BUILD_JOBS:-2}"
export MAKEFLAGS="-j$CMAKE_BUILD_PARALLEL_LEVEL"
(
  cd ros
  colcon build --executor sequential --cmake-args -DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE=/usr/bin/python3 '-DCMAKE_CXX_FLAGS_RELEASE=-O2 -DNDEBUG'
)
bash doctor.sh
