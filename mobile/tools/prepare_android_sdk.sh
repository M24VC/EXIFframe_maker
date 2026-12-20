#!/usr/bin/env bash
set -euo pipefail

# Buildozer 1.6 currently selects the newest preview build-tools (38.0.0rc2)
# and then fails because its bundled sdkmanager cannot install that package.
# Install the stable API 34 tools first, then let buildozer.spec skip SDK updates.
SDK_ROOT="${BUILDOZER_ANDROID_SDK_ROOT:-$HOME/.buildozer/android/platform/android-sdk}"
SDKMANAGER="$SDK_ROOT/tools/bin/sdkmanager"
TOOLS_URL="https://dl.google.com/android/repository/commandlinetools-linux-6514223_latest.zip"

if [[ -x "$SDKMANAGER" ]] \
  && [[ -d "$SDK_ROOT/platforms/android-34" ]] \
  && [[ -d "$SDK_ROOT/build-tools/34.0.0" ]]; then
  echo "Android SDK packages already available at $SDK_ROOT"
  exit 0
fi

mkdir -p "$SDK_ROOT"
tmp_zip="$(mktemp)"
trap 'rm -f "$tmp_zip"' EXIT
curl -fsSL "$TOOLS_URL" -o "$tmp_zip"
unzip -q "$tmp_zip" -d "$SDK_ROOT"

printf 'y\n%.0s' {1..20} | "$SDKMANAGER" --sdk_root="$SDK_ROOT" --licenses >/dev/null
printf 'y\n%.0s' {1..20} | "$SDKMANAGER" --sdk_root="$SDK_ROOT" \
  "platform-tools" \
  "platforms;android-34" \
  "build-tools;34.0.0"

echo "Android SDK ready at $SDK_ROOT"
