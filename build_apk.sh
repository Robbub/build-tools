#!/bin/bash
set -e

echo "🚀 === APK PIPELINE START ==="

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$SCRIPT_DIR/.."

# Find the Android project folder by looking for gradlew and app/build.gradle
ANDROID_DIR=$(find "$PROJECT_ROOT" -type f -name "gradlew" -exec dirname {} \; | head -n 1)

if [ -z "$ANDROID_DIR" ]; then
    echo "❌ Could not find Android project (gradlew not found)."
    exit 1
fi

APK_PATH="$ANDROID_DIR/app/build/outputs/apk/release/app-release.apk"
UPLOAD_SCRIPT="$SCRIPT_DIR/upload_to_drive.py"

echo "📁 Project root: $PROJECT_ROOT"
echo "📱 Android project: $ANDROID_DIR"

if [ ! -f "$APK_PATH" ]; then
    echo "❌ APK not found at:"
    echo "$APK_PATH"
    echo ""
    echo "👉 Ask your groupmate to run the release build first:"
    echo "   cd \"$ANDROID_DIR\""
    echo "   ./gradlew assembleRelease"
    exit 1
fi

echo "📦 APK found:"
echo "$APK_PATH"

python3 "$UPLOAD_SCRIPT" "$APK_PATH"

echo "✅ PIPELINE COMPLETE"