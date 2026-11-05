import { app } from "../../../scripts/app.js";

const DEBUG = false;
const log = (...args) => {
    if (DEBUG) console.log("[InstantFilmFrame]", ...args);
};

/**
 * 5大プリセット定義 (instant_config.py と同期)
 */
const STYLE_PRESETS = {
    "Classic 70s Square (SX-70)": {
        "frame_aspect": "Square (1:1)",
        "paper_tone": "Warm Ivory",
        "emulation_strength": 75,
        "handwriting_style": "Traveler Marker (無造作な油性マジック)",
        "ink_color": "Marker Black",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
    },
    "Nostalgic 90s Snap (600)": {
        "frame_aspect": "Square (1:1)",
        "paper_tone": "Pure White",
        "emulation_strength": 65,
        "handwriting_style": "Diary Pen (丁寧な日常ボールペン)",
        "ink_color": "Ballpoint Blue",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
    },
    "Heisei Cheki Mini (Pop)": {
        "frame_aspect": "Mini Vertical (3:4)",
        "paper_tone": "Pure White",
        "emulation_strength": 55,
        "handwriting_style": "Heisei Pop (放課後・チェキ丸文字)",
        "ink_color": "Posca Pink",
        "layout_mode": "Left Stacked (Caption & Date)",
        "font_scale": 1.05,
    },
    "Archival Field Note (Doc)": {
        "frame_aspect": "Wide (4:3)",
        "paper_tone": "Aged Vintage",
        "emulation_strength": 70,
        "handwriting_style": "Archivist Note (几帳面な記録・万年筆)",
        "ink_color": "Stamp Navy",
        "layout_mode": "Left Stacked (Caption & Date)",
        "font_scale": 0.95,
    },
    "Midnight Dark Frame (Noir)": {
        "frame_aspect": "Square (1:1)",
        "paper_tone": "Matte Black",
        "emulation_strength": 80,
        "handwriting_style": "Cinema Monologue (繊細な独白スクリプト)",
        "ink_color": "Metallic Silver",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
    },
};

const LINKED_WIDGET_NAMES = [
    "frame_aspect",
    "paper_tone",
    "emulation_strength",
    "handwriting_style",
    "ink_color",
    "layout_mode",
    "font_scale",
];

app.registerExtension({
    name: "InstantFilmFrame.PresetSync",

    async nodeCreated(node) {
        if (node.comfyClass !== "InstantFilmFrame") return;

        const presetWidget = node.widgets?.find(w => w.name === "style_preset");
        if (!presetWidget) return;

        let isApplyingPreset = false;

        const applyPreset = (presetName) => {
            if (presetName === "Custom") return;
            const targetValues = STYLE_PRESETS[presetName];
            if (!targetValues) return;

            isApplyingPreset = true;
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
                isApplyingPreset = false;
            }
            node.setDirtyCanvas(true, true);
        };

        // プリセット変更時のイベントフック
        const origPresetCallback = presetWidget.callback;
        presetWidget.callback = function (value) {
            applyPreset(value);
            if (origPresetCallback) origPresetCallback.apply(this, arguments);
        };

        // 個別ウィジェットが手動変更されたら Custom に切り替え
        LINKED_WIDGET_NAMES.forEach(widgetName => {
            const w = node.widgets?.find(widget => widget.name === widgetName);
            if (!w) return;

            const origCallback = w.callback;
            w.callback = function (val) {
                if (!isApplyingPreset && presetWidget.value !== "Custom") {
                    presetWidget.value = "Custom";
                }
                if (origCallback) origCallback.apply(this, arguments);
            };
        });
    }
});
