import { app } from "../../../scripts/app.js";

const DEBUG = false;
const log = (...args) => {
    if (DEBUG) console.log("[InstantFilmFrame]", ...args);
};

/**
 * 手書きスタイル枠ごとのフォント候補定義（第2階層バリエーション連動）
 */
const STYLE_FONT_GROUPS = {
    "Diary Pen (日常メモ・大人の走り書き)": [
        "Auto (推奨: 適当ポエム)",
        "適当ポエム (無造作日常メモ)",
        "適当ポエム Bold (サインペン)",
        "Zen Kurenaido (丁寧ボールペン)",
        "Yomogi (繊細独白)",
        "851手書き雑 (殴り書きメモ)",
        "無心 (脱力手書き)",
    ],
    "Heisei Pop (チェキ・ポスカ丸文字)": [
        "Auto (推奨: 瀬戸フォント)",
        "瀬戸フォント (親しみ丸文字)",
        "Hachi Maru Pop (昭和平成ポップ)",
        "FZコロタ (カフェ細字)",
    ],
    "Traveler Marker (太マーカー・油性マジック)": [
        "Auto (推奨: 適当ポエム Bold)",
        "適当ポエム Bold (サインペン)",
        "Yusei Magic (油性マジック)",
        "851マカポップ (太マーカー)",
        "RocknRoll One (活字ポップ)",
    ],
    "Archivist Note (万年筆・記録・古文書)": [
        "Auto (推奨: Yuji Syuku)",
        "Yuji Syuku (佑字 肅・万年筆)",
        "Klee One (几帳面硬筆)",
        "なにフォント (筆ペン)",
        "851チカラヅヨク (感情筆致)",
    ],
    "Cinema Monologue (繊細独白・英字スクリプト)": [
        "Auto (推奨: しねきゃぷしょん)",
        "しねきゃぷしょん (映画字幕)",
        "Caveat Brush (流麗英字)",
        "Pinyon Script (流麗カリグラフィー)",
        "Slackside One (脱力サインペン)",
    ],
    "All Fonts (全書体から選択)": [
        "Auto (推奨: 適当ポエム)",
        "Yusei Magic (油性マジック)",
        "851マカポップ (太マーカー)",
        "RocknRoll One (活字ポップ)",
        "適当ポエム (無造作日常メモ)",
        "適当ポエム Bold (サインペン)",
        "Zen Kurenaido (丁寧ボールペン)",
        "Yomogi (繊細独白)",
        "851手書き雑 (殴り書きメモ)",
        "無心 (脱力手書き)",
        "瀬戸フォント (親しみ丸文字)",
        "Hachi Maru Pop (昭和平成ポップ)",
        "FZコロタ (カフェ細字)",
        "Yuji Syuku (佑字 肅・万年筆)",
        "Klee One (几帳面硬筆)",
        "なにフォント (筆ペン)",
        "851チカラヅヨク (感情筆致)",
        "しねきゃぷしょん (映画字幕)",
        "Caveat Brush (流麗英字)",
        "Pinyon Script (流麗カリグラフィー)",
        "Slackside One (脱力サインペン)",
    ],
};

// 旧スタイル名のマッピング（後方互換）
const LEGACY_STYLE_MAP = {
    "Traveler Marker (無造作な油性マジック)": "Traveler Marker (太マーカー・油性マジック)",
    "Diary Pen (丁寧な日常ボールペン)": "Diary Pen (日常メモ・大人の走り書き)",
    "Heisei Pop (放課後・チェキ丸文字)": "Heisei Pop (チェキ・ポスカ丸文字)",
    "Archivist Note (几帳面な記録・万年筆)": "Archivist Note (万年筆・記録・古文書)",
    "Cinema Monologue (繊細な独白スクリプト)": "Cinema Monologue (繊細独白・英字スクリプト)",
};

/**
 * 5大プリセット定義 (後方互換用)
 */
const STYLE_PRESETS = {
    "Classic 70s Square (SX-70)": {
        "frame_format": "Square (Polaroid)",
        "paper_tone": "Warm Ivory",
        "emulation_strength": 75,
        "handwriting_style": "Traveler Marker (太マーカー・油性マジック)",
        "font_choice": "Auto (推奨: 適当ポエム Bold)",
        "ink_color": "Marker Black",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
        "handwriting_wobble": 60,
    },
    "Nostalgic 90s Snap (600)": {
        "frame_format": "Square (Polaroid)",
        "paper_tone": "Pure White",
        "emulation_strength": 65,
        "handwriting_style": "Diary Pen (日常メモ・大人の走り書き)",
        "font_choice": "Auto (推奨: 適当ポエム)",
        "ink_color": "Ballpoint Blue",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
        "handwriting_wobble": 50,
    },
    "Heisei Cheki Mini (Pop)": {
        "frame_format": "Portrait (Vertical)",
        "paper_tone": "Pure White",
        "emulation_strength": 55,
        "handwriting_style": "Heisei Pop (チェキ・ポスカ丸文字)",
        "font_choice": "Auto (推奨: 瀬戸フォント)",
        "ink_color": "Posca Pink",
        "layout_mode": "Left Stacked (Caption & Date)",
        "font_scale": 1.05,
        "handwriting_wobble": 55,
    },
    "Archival Field Note (Doc)": {
        "frame_format": "Landscape (Wide)",
        "paper_tone": "Aged Vintage",
        "emulation_strength": 70,
        "handwriting_style": "Archivist Note (万年筆・記録・古文書)",
        "font_choice": "Auto (推奨: Yuji Syuku)",
        "ink_color": "Stamp Navy",
        "layout_mode": "Left Stacked (Caption & Date)",
        "font_scale": 0.95,
        "handwriting_wobble": 25,
    },
    "Midnight Dark Frame (Noir)": {
        "frame_format": "Square (Polaroid)",
        "paper_tone": "Matte Black",
        "emulation_strength": 80,
        "handwriting_style": "Cinema Monologue (繊細独白・英字スクリプト)",
        "font_choice": "Auto (推奨: しねきゃぷしょん)",
        "ink_color": "Metallic Silver",
        "layout_mode": "Center Caption + Right Date",
        "font_scale": 1.00,
        "handwriting_wobble": 40,
    },
};

app.registerExtension({
    name: "InstantFilmFrame.FormatAndPresetSync",

    async nodeCreated(node) {
        if (node.comfyClass !== "InstantFilmFrame") return;

        const formatWidget = node.widgets?.find(w => w.name === "frame_format");
        const presetWidget = node.widgets?.find(w => w.name === "style_preset");
        const styleWidget = node.widgets?.find(w => w.name === "handwriting_style");
        const fontChoiceWidget = node.widgets?.find(w => w.name === "font_choice");

        let isUpdating = false;

        // 手書きスタイル枠 ⇄ フォント選択の動的連動
        const updateFontChoiceOptions = (styleValue, preserveValue = true) => {
            if (!fontChoiceWidget) return;

            const mappedStyle = LEGACY_STYLE_MAP[styleValue] || styleValue;
            const targetOptions = STYLE_FONT_GROUPS[mappedStyle] || STYLE_FONT_GROUPS["All Fonts (全書体から選択)"];

            if (targetOptions && targetOptions.length > 0) {
                fontChoiceWidget.options.values = [...targetOptions];

                const curVal = fontChoiceWidget.value;
                if (!preserveValue || !targetOptions.includes(curVal)) {
                    fontChoiceWidget.value = targetOptions[0];
                }
            }
            node.setDirtyCanvas(true, true);
        };

        if (styleWidget && fontChoiceWidget) {
            // 初期状態の同期
            updateFontChoiceOptions(styleWidget.value, true);

            const origStyleCallback = styleWidget.callback;
            styleWidget.callback = function (value) {
                updateFontChoiceOptions(value, false);
                if (origStyleCallback) origStyleCallback.apply(this, arguments);
                node.setDirtyCanvas(true, true);
            };
        }

        // ワークフロー読み込み時（onConfigure）の同期
        const origOnConfigure = node.onConfigure;
        node.onConfigure = function () {
            if (origOnConfigure) origOnConfigure.apply(this, arguments);
            if (styleWidget && fontChoiceWidget) {
                updateFontChoiceOptions(styleWidget.value, true);
            }
        };

        // 構図 (frame_format) 変更時の再描画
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
                if (isUpdating || presetName === "Custom") return;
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
                    if (styleWidget && fontChoiceWidget) {
                        updateFontChoiceOptions(styleWidget.value, true);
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
