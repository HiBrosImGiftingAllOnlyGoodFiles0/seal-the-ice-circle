# Ember for Android

Install Node.js and run `npm install`, then `npm run build` in this directory to create the offline web game in `web/`. The prop meshes are included in `assets/props.json`.

## Packaging on Windows

Set JAVA_HOME to a JDK 21 installation. The build expects the Android 35 platform and Build Tools in these locations relative to this folder.

- `../.seal-tools/sdk-platform-35_r02/android-35/android.jar`
- `../.seal-tools/sdk-build-tools_r35_windows/android-15/` containing aapt2, zipalign and lib

Run `npm run apk`. The script generates a local signing key if needed. Keep your key and password private. A locally signed build cannot update a copy signed with another key.

The right-hand jump button appears on the ice. Aim toward your landing spot and tap near the edge. Tap the objective to let the game find the path and time the jumps.
