# ALAZAB Digital Brand Kit

- 00-original: original four PNG files, unchanged.
- 01-master: transparent PNG icons and logos, navy / white.
- 02-web: favicons, WebP logos, PWA and maskable icons, manifest and HTML head snippet. Deploy one variant at web root.
- 03-android: copy one variant's res directory into app/src/main/res; set android:icon and android:roundIcon to @mipmap/ic_launcher and @mipmap/ic_launcher_round. Play Store 512 included.
- 04-ios: legacy iPhone/iPad catalog and separate universal light/dark catalog for modern Xcode. Select one catalog. App Store 1024 opaque.
- 05-desktop: Windows ICO and tiles, macOS ICNS and Xcode catalog, Linux hicolor icons.
- 06-social: social avatars, banners and Open Graph.
- 07-email: transparent signature logos.
- 08-cross-platform: source assets for Electron, Tauri, Flutter and React Native tooling.

Colors for added backgrounds: #030957 / #FFFFFF. Brand accent reference: #FFB900. Original artwork colors and text are unchanged, including al-azab.co and made in alazab. Navy artwork on light backgrounds; white artwork on dark backgrounds. Source is raster PNG: larger sizes are resampled, not true vector. Fine details may be difficult to read at favicon sizes. No SVG vector reconstruction or platform build/store submission was performed. Android round legacy assets use the same artwork; OS masking may vary. Inspect in target app before release.
