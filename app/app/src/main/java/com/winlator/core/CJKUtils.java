package com.winlator.core;

import android.content.Context;

import com.winlator.xenvironment.RootFS;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;

public abstract class CJKUtils {
    private static final String FONT_FILE = "wqy-microhei.ttc";
    private static final String FONT_FAMILY = "WenQuanYi Micro Hei";
    private static final String CODEPAGE_KEY = "System\\ControlSet001\\Control\\Nls\\Codepage";
    private static final String FONTS_KEY = "Software\\Microsoft\\Windows NT\\CurrentVersion\\Fonts";
    private static final String SUBSTITUTES_KEY = "Software\\Microsoft\\Windows NT\\CurrentVersion\\FontSubstitutes";
    private static final String SYSTEM_LINK_KEY = "Software\\Microsoft\\Windows NT\\CurrentVersion\\FontLink\\SystemLink";
    private static final String FONT_ASSOC_KEY = "System\\ControlSet001\\Control\\FontAssoc\\Associated Charset";

    private static final String[] FONT_SUBSTITUTES = {
        "MS Shell Dlg", "MS Shell Dlg 2", "MS Sans Serif", "MS Serif",
        "Helvetica", "Arial", "Segoe UI",
        "SimSun", "NSimSun", "SimHei", "KaiTi", "FangSong",
        "Microsoft YaHei", "Microsoft YaHei UI",
        "Microsoft JhengHei", "Microsoft JhengHei UI", "MingLiU", "PMingLiU",
        "\u5b8b\u4f53", "\u65b0\u5b8b\u4f53", "\u9ed1\u4f53",
        "\u6977\u4f53", "\u4eff\u5b8b", "\u5fae\u8f6f\u96c5\u9ed1"
    };

    public static void apply(Context context) {
        try {
            File root = RootFS.find(context).getRootDir();
            File sourceFont = new File(root, "usr/share/fonts/truetype/wqy/" + FONT_FILE);
            File[] containers = new File(root, "home").listFiles();
            if (containers == null || !sourceFont.isFile()) return;

            for (File dir : containers) {
                if (!dir.isDirectory() || !dir.getName().startsWith(RootFS.USER + "-")) continue;
                File wineDir = new File(dir, ".wine");
                if (!new File(wineDir, "system.reg").isFile()) continue;
                try {
                    applyToContainer(wineDir, sourceFont);
                    android.util.Log.i("CJKUtils", "CJK applied to " + dir.getName());
                }
                catch (Throwable e) {
                    android.util.Log.e("CJKUtils", "CJK failed for " + dir.getName(), e);
                }
            }
        }
        catch (Throwable ignored) {}
    }

    private static void applyToContainer(File wineDir, File sourceFont) throws Exception {
        File fontsDir = new File(wineDir, "drive_c/windows/Fonts");
        if (!fontsDir.isDirectory() && !fontsDir.mkdirs()) return;

        File targetFont = new File(fontsDir, FONT_FILE);
        if (!targetFont.isFile() || targetFont.length() != sourceFont.length()) copyFile(sourceFont, targetFont);

        // Respect the font chosen in Container Settings (stored by WineUtils.setSystemFont); default to WenQuanYi.
        File userRegFile = new File(wineDir, "user.reg");
        String chosenFont = FONT_FAMILY;
        if (userRegFile.isFile()) {
            try (WineRegistryEditor userReader = new WineRegistryEditor(userRegFile)) {
                String savedFont = userReader.getStringValue(WineUtils.SYSTEM_FONT_KEY, WineUtils.SYSTEM_FONT_VALUE, "");
                if (!savedFont.isEmpty()) chosenFont = WineUtils.normalizeSystemFontFace(savedFont);
            }
            catch (Throwable ignored) {}
        }

        try (WineRegistryEditor registryEditor = new WineRegistryEditor(new File(wineDir, "system.reg"))) {
            registryEditor.setCreateKeyIfNotExist(false);
            registryEditor.setStringValue(CODEPAGE_KEY, "ACP", "936");
            registryEditor.setStringValue(CODEPAGE_KEY, "OEMCP", "936");
            registryEditor.setStringValue(CODEPAGE_KEY, "MACCP", "10008");
            registryEditor.setStringValue(FONTS_KEY, FONT_FAMILY + " (TrueType)", FONT_FILE);
            for (String name : FONT_SUBSTITUTES) {
                // Keep a user-selected real font family (e.g. Arial) instead of substituting it with WenQuanYi.
                if (name.equalsIgnoreCase(chosenFont)) registryEditor.removeValue(SUBSTITUTES_KEY, name);
                else registryEditor.setStringValue(SUBSTITUTES_KEY, name, FONT_FAMILY);
            }

            // Wine only honors SystemLink for real (non-substituted) families, so keep Tahoma/Microsoft Sans Serif out of
            // FontSubstitutes and give them the CJK font as a linked fallback.
            registryEditor.removeValue(SUBSTITUTES_KEY, "Tahoma");
            registryEditor.removeValue(SUBSTITUTES_KEY, "Microsoft Sans Serif");
            registryEditor.setMultiStringValue(SYSTEM_LINK_KEY, "Tahoma", new String[]{FONT_FILE + "," + FONT_FAMILY});
            registryEditor.setMultiStringValue(SYSTEM_LINK_KEY, "Microsoft Sans Serif", new String[]{FONT_FILE + "," + FONT_FAMILY});
            if (!chosenFont.equalsIgnoreCase(FONT_FAMILY)) {
                registryEditor.setMultiStringValue(SYSTEM_LINK_KEY, chosenFont, new String[]{FONT_FILE + "," + FONT_FAMILY});
            }

            registryEditor.setCreateKeyIfNotExist(true);
            registryEditor.setStringValue(FONT_ASSOC_KEY, "ANSI(00)", "yes");
        }

        // Stock UI fonts (menus, toolbar, list view, status bar) come from WindowMetrics; apply the chosen font
        // (WenQuanYi by default) so Chinese renders on the very first Wine start.
        if (userRegFile.isFile()) {
            try (WineRegistryEditor userRegistry = new WineRegistryEditor(userRegFile)) {
                WineUtils.setSystemFont(userRegistry, chosenFont);
                // Winlator has no XIM server; Wine's local XIC path mis-converts Unicode keysyms
                // (e.g. CJK input from the Android IME), while the XLookupString path handles them.
                userRegistry.setStringValue("Software\\Wine\\X11 Driver", "UseXIM", "N");
                // Wine's update_codepage() rewrites SystemLink/FontSubstitutes on first run when "Codepages"
                // is missing, wiping the custom font fallback set above. Pre-seed matching values so it skips.
                int logPixels = userRegistry.getDwordValue("Control Panel\\Desktop", "LogPixels", 96);
                userRegistry.setStringValue("Software\\Wine\\Fonts", "Codepages", "936,936");
                userRegistry.setDwordValue("Software\\Wine\\Fonts", "LogPixels", logPixels);
            }
        }
    }

    private static void copyFile(File source, File target) throws Exception {
        File parent = target.getParentFile();
        if (parent != null && !parent.isDirectory()) parent.mkdirs();
        try (InputStream in = new FileInputStream(source); OutputStream out = new FileOutputStream(target)) {
            byte[] buffer = new byte[65536];
            int count;
            while ((count = in.read(buffer)) != -1) out.write(buffer, 0, count);
        }
    }
}
