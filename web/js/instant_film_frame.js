import { app } from "../../../scripts/app.js";

const DEBUG = false;
const log = (...args) => {
    if (DEBUG) console.log("[InstantFilmFrame]", ...args);
};

/**
 * 構図連動の推奨デフォルト設定 (Frame Format Defaults)
 */
const FORMAT_RECOMMENDED_SETTINGS = {
    "Portrait (Vertical)": {
        "paper_tone": "Pure White",
        "emulation_strength": 65,
        "paper_texture": 70,
        "handwriting_style": "Diary Pen (丁寧な日常ボールペン)",
        "ink_color": "Ballpoint Blue",
        "layout_mode": "Center Caption + Right Date",
    },
    "Square (Polaroid)": {
        "paper_tone": "Warm Ivory",
        "emulation_strength": 75,
        "paper_texture": 70,
        "handwriting_style": "Traveler Marker (無造作な油性マジック)",
        "ink_color": "Marker Black",
        "layout_mode": "Center Caption + Right Date",
    },
    "Landscape (Wide)": {
        "paper_tone": "Pure White",
        "emulation_strength": 65,
        "paper_texture": 70,
        "handwriting_style": "Archivist Note (几帳面な記録・万年筆)",
        "ink_color": "Stamp Navy",
        "layout_mode": "Left Stacked (Caption & Date)",
    },
};

/**
 * 5大プリセット定義 (後方互換用)
 */
const STYLE_PRESETS = {
    "Classic 70s Square (SX-70)": {
        "frame_format": "Square (Polaroid)",
        "paper_tone": "Warm Ivory",
        "emulation_strength": 75,
        "handwriting_style": "Traveler Marker (無造作な油性マジック)",
        "ink_color": "Marker Black",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
    },
    "Nostalgic 90s Snap (600)": {
        "frame_format": "Square (Polaroid)",
        "paper_tone": "Pure White",
        "emulation_strength": 65,
        "handwriting_style": "Diary Pen (丁寧な日常ボールペン)",
        "ink_color": "Ballpoint Blue",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
    },
    "Heisei Cheki Mini (Pop)": {
        "frame_format": "Portrait (Vertical)",
        "paper_tone": "Pure White",
        "emulation_strength": 55,
        "handwriting_style": "Heisei Pop (放課後・チェキ丸文字)",
        "ink_color": "Posca Pink",
        "layout_mode": "Left Stacked (Caption & Date)",
        "font_scale": 1.05,
    },
    "Archival Field Note (Doc)": {
        "frame_format": "Landscape (Wide)",
        "paper_tone": "Aged Vintage",
        "emulation_strength": 70,
        "handwriting_style": "Archivist Note (几帳面な記録・万年筆)",
        "ink_color": "Stamp Navy",
        "layout_mode": "Left Stacked (Caption & Date)",
        "font_scale": 0.95,
    },
    "Midnight Dark Frame (Noir)": {
        "frame_format": "Square (Polaroid)",
        "paper_tone": "Matte Black",
        "emulation_strength": 80,
        "handwriting_style": "Cinema Monologue (繊細な独白スクリプト)",
        "ink_color": "Metallic Silver",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
    },
};

app.registerExtension({
    name: "InstantFilmFrame.FormatAndPresetSync",

    async nodeCreated(node) {
        if (node.comfyClass !== "InstantFilmFrame") return;

        const formatWidget = node.widgets?.find(w => w.name === "frame_format");
        const presetWidget = node.widgets?.find(w => w.name === "style_preset");

        let isUpdating = false;

        // 構図 (frame_format) 変更時の推奨デフォルト同期（ユーザーが未カスタマイズの場合）
        if (formatWidget) {
            const origFormatCallback = formatWidget.callback;
            formatWidget.callback = function (value) {
                if (origFormatCallback) origFormatCallback.apply(this, arguments);
                node.setDirtyCanvas(true, true);
            };
        }

        // 旧 style_preset 変更時のイベントフック（後方互換）
        if (presetWidget) {
            const applyPreset = (presetName) => {
                if (presetName === "Custom") return;
                const targetValues = STYLE_PRESETS[presetName];
                if (!targetValues) return;

                isUpdating = true;
                try {
                    for (const [key, value] of Object.entries(targetValues)) {
                        const w = node.widgets?.find(w => w.name === key);
                        if (w && w.value !== value) {
                            w.value = value;
                            if (w.callback) {
                                try { w.callback(value); } catch (e) { log("callback error", key, e); }
                            }
                        }
                    }
                } finally {
                    isUpdating = false;
                }
                node.setDirtyCanvas(true, true);
            };

            const origPresetCallback = presetWidget.callback;
            presetWidget.callback = function (value) {
                applyPreset(value);
                if (origPresetCallback) origPresetCallback.apply(this, arguments);
            };
        }
    }
});
