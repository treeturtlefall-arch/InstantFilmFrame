import { app } from "../../../scripts/app.js";

const DEBUG = false;
const log = (...args) => {
    if (DEBUG) console.log("[InstantFilmFrame]", ...args);
};

/**
 * Python側 (nodes.py / instant_config.py) から渡されたスタイル別フォント定義を取得する
 */
function getStyleFontGroups(node, fontChoiceWidget) {
    if (fontChoiceWidget?.options?.style_font_groups) {
        return fontChoiceWidget.options.style_font_groups;
    }
    const nodeData = node.constructor?.nodeData;
    const req = nodeData?.input?.required;
    if (req?.font_choice?.[1]?.style_font_groups) {
        return req.font_choice[1].style_font_groups;
    }
    return null;
}

app.registerExtension({
    name: "InstantFilmFrame.FormatAndFontSync",

    async nodeCreated(node) {
        if (node.comfyClass !== "InstantFilmFrame") return;

        const formatWidget = node.widgets?.find(w => w.name === "frame_format");
        const styleWidget = node.widgets?.find(w => w.name === "handwriting_style");
        const fontChoiceWidget = node.widgets?.find(w => w.name === "font_choice");

        // 手書きスタイル枠 ⇄ フォント選択の動的連動
        const updateFontChoiceOptions = (styleValue, preserveValue = true) => {
            if (!fontChoiceWidget) return;

            const groups = getStyleFontGroups(node, fontChoiceWidget);
            const targetOptions = groups ? (groups[styleValue] || groups["All Fonts (Direct Access)"]) : null;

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
    }
});
