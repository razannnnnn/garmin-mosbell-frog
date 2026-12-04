import Toybox.Graphics;
import Toybox.Lang;
import Toybox.System;
import Toybox.Timer;
import Toybox.WatchUi;

class MosbellFrogView extends WatchUi.WatchFace {
    // Scene UI color tables indexed by FrogLogic.SCENE_*
    private const TIME_COLORS = [0xFFFDF5, 0xFFFDF5, 0xFFFDF5, 0xFFF6E5, 0xF0E3BD] as Array<Number>;
    private const SHADOW_COLORS = [0x26352D, 0x26352D, 0x3A2B22, 0x26232D, 0x131A26] as Array<Number>;
    private const LABEL_COLORS = [0xF0E3BD, 0xF4F0E0, 0xF5EED6, 0xF6D99B, 0xC6D0D8] as Array<Number>;

    private const BURST_INTERVAL_MS = 350;
    private const BURST_MAX_TICKS = 6;
    private const COOLDOWN_MS = 3000;

    private var _assets as SceneAssets;
    private var _settings as Dictionary<Symbol, Object>;
    private var _isSleeping as Boolean = false;

    private var _animTimer as Timer.Timer;
    private var _animTick as Number = 0;
    private var _inCooldown as Boolean = false;

    function initialize() {
        WatchFace.initialize();
        _assets = new SceneAssets();
        _settings = FrogLogic.loadSettings();
        _animTimer = new Timer.Timer();
    }

    function reloadSettings() as Void {
        _settings = FrogLogic.loadSettings();
    }

    function onLayout(dc as Dc) as Void {
        _assets.loadCommon();
    }

    function onShow() as Void {
        _isSleeping = false;
        reloadSettings();
        _startBurst();
    }

    function onHide() as Void {
        _stopAnim();
    }

    function onExitSleep() as Void {
        _isSleeping = false;
        _startBurst();
        WatchUi.requestUpdate();
    }

    function onEnterSleep() as Void {
        _isSleeping = true;
        _stopAnim();
        WatchUi.requestUpdate();
    }

    private function _startBurst() as Void {
        _stopAnim();
        if (_isSleeping) {
            return;
        }
        var ambient = _settings[:ambientFx] as Boolean;
        var sleepZ = _settings[:nightSleepZ] as Boolean;
        if (!ambient && !sleepZ) {
            return;
        }
        _animTick = 0;
        _inCooldown = false;
        _animTimer.start(method(:onAnimTick), BURST_INTERVAL_MS, true);
    }

    private function _stopAnim() as Void {
        _animTimer.stop();
        _animTick = 0;
        _inCooldown = false;
    }

    function onAnimTick() as Void {
        if (_isSleeping) {
            _stopAnim();
            return;
        }
        if (_inCooldown) {
            _inCooldown = false;
            _animTick = 0;
            _animTimer.stop();
            _animTimer.start(method(:onAnimTick), BURST_INTERVAL_MS, true);
            WatchUi.requestUpdate();
            return;
        }
        _animTick += 1;
        WatchUi.requestUpdate();
        if (_animTick >= BURST_MAX_TICKS) {
            _inCooldown = true;
            _animTimer.stop();
            _animTimer.start(method(:onAnimTick), COOLDOWN_MS, false);
        }
    }

    function onUpdate(dc as Dc) as Void {
        var devSettings = System.getDeviceSettings();
        if (System has :getDisplayMode) {
            var mode = System.getDisplayMode();
            if (mode == System.DISPLAY_MODE_OFF) {
                return;
            }
            if (mode == System.DISPLAY_MODE_LOW_POWER) {
                _renderAod(dc, devSettings.is24Hour);
                return;
            }
        } else if (_isSleeping && (devSettings has :requiresBurnInProtection) && devSettings.requiresBurnInProtection) {
            _renderAod(dc, devSettings.is24Hour);
            return;
        }

        if (_isSleeping) {
            _renderAod(dc, devSettings.is24Hour);
            return;
        }

        _renderHighPower(dc, devSettings.is24Hour);
    }

    private function _renderAod(dc as Dc, is24Hour as Boolean) as Void {
        _assets.loadCommon();
        var clock = System.getClockTime();
        var shift = FrogLogic.getAodShift(clock.min);
        var sx = shift[0];
        var sy = shift[1];

        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();

        var cx = dc.getWidth() / 2 + sx;
        var timeStr = FrogLogic.formatTime(clock.hour, clock.min, is24Hour);

        if (_assets.timeAodFont != null) {
            dc.setColor(0x8DA684, Graphics.COLOR_TRANSPARENT);
            dc.drawText(cx, 144 + sy, _assets.timeAodFont as WatchUi.FontResource, timeStr, Graphics.TEXT_JUSTIFY_CENTER);
        }

        if ((_settings[:showDate] as Boolean) && _assets.labelFont != null) {
            dc.setColor(0x6D8267, Graphics.COLOR_TRANSPARENT);
            var aodDate = FrogLogic.formatDateNow(_settings[:dateLang] as Number);
            dc.drawText(cx, 210 + sy, _assets.labelFont as WatchUi.FontResource, aodDate, Graphics.TEXT_JUSTIFY_CENTER);
        }

        // Ultra-thin 1-logical-px sleeping frog silhouette (keeps total AOD lit pixels ~2.3%)
        dc.setColor(0x9E8D5B, Graphics.COLOR_TRANSPARENT);
        var ox = cx - 21;
        var oy = 252 + sy;
        dc.fillRectangle(ox + 6, oy, 9, 3);
        dc.fillRectangle(ox + 27, oy, 9, 3);
        dc.fillRectangle(ox + 3, oy + 3, 3, 3);
        dc.fillRectangle(ox + 15, oy + 3, 12, 3);
        dc.fillRectangle(ox + 36, oy + 3, 3, 3);
        dc.fillRectangle(ox, oy + 6, 3, 6);
        dc.fillRectangle(ox + 9, oy + 6, 6, 3);
        dc.fillRectangle(ox + 27, oy + 6, 6, 3);
        dc.fillRectangle(ox + 39, oy + 6, 3, 6);
        dc.fillRectangle(ox + 3, oy + 12, 36, 3);
    }

    private function _renderHighPower(dc as Dc, is24Hour as Boolean) as Void {
        _assets.loadCommon();

        var clock = System.getClockTime();
        var layout = _settings[:layoutMode] as Number;
        var sceneMode = _settings[:sceneMode] as Number;
        var manualScene = _settings[:manualScene] as Number;
        var timeBasedChar = _settings[:timeBasedChar] as Boolean;
        var showSleepZ = _settings[:nightSleepZ] as Boolean;
        var showAmbient = _settings[:ambientFx] as Boolean;
        var showDate = _settings[:showDate] as Boolean;
        var m1 = _settings[:metric1] as Number;
        var m2 = _settings[:metric2] as Number;

        var scene = FrogLogic.resolveScene(clock.hour, sceneMode, manualScene);
        var snap = FrogLogic.readSensorSnapshot();
        var goalReached = snap[:goalReached] as Boolean;
        var pose = FrogLogic.resolvePose(clock.hour, clock.min, timeBasedChar, scene, goalReached);
        var frameIdx = (_animTick % 2);
        var timeStr = FrogLogic.formatTime(clock.hour, clock.min, is24Hour);
        var dateStr = FrogLogic.formatDateNow(_settings[:dateLang] as Number);
        var batPct = snap[:battery] as Number?;
        var batStr = FrogLogic.formatMetricValue(FrogLogic.METRIC_BATTERY, snap);
        var cx = dc.getWidth() / 2;

        if (layout == FrogLogic.LAYOUT_MINIMAL) {
            _assets.releaseBackground();
            _renderMinimalLayout(dc, cx, timeStr, dateStr, showDate, pose, frameIdx, m1, snap, goalReached);
            return;
        }

        // Draw active 390x390 pond diorama background
        var bg = _assets.getBackground(scene);
        if (bg != null) {
            dc.drawBitmap(0, 0, bg);
        } else {
            dc.setColor(0x141D2B, 0x141D2B);
            dc.clear();
        }

        var timeCol = TIME_COLORS[scene];
        var shadowCol = SHADOW_COLORS[scene];
        var labelCol = LABEL_COLORS[scene];

        if (layout == FrogLogic.LAYOUT_CLASSIC) {
            _drawBatteryTop(dc, cx, 30, batPct, batStr, labelCol, shadowCol);
            _drawOutlinedText(dc, cx, 63, _assets.timeFont, timeStr, timeCol, shadowCol);
            if (showDate) {
                _drawShadowText(dc, cx, 126, _assets.labelFont, dateStr, labelCol, shadowCol);
            }
            _drawMochi(dc, cx, 222, pose, frameIdx);
            _drawMetricsBar(dc, cx, 321, m1, m2, snap, goalReached, labelCol, shadowCol, true);
        } else {
            // LAYOUT_CHAR_FOCUS
            _drawOutlinedText(dc, cx, 48, _assets.timeFont, timeStr, timeCol, shadowCol);
            if (showDate) {
                _drawShadowText(dc, cx, 108, _assets.labelFont, dateStr + "  " + batStr, labelCol, shadowCol);
            }
            _drawMochi(dc, cx, 216, pose, frameIdx);
            _drawMetricsBar(dc, cx, 327, m1, FrogLogic.METRIC_NONE, snap, goalReached, labelCol, shadowCol, false);
        }

        // Ambient fireflies on Moonlit Pond
        if (showAmbient && scene == FrogLogic.SCENE_MOONLIT && _assets.fxFirefly != null) {
            var ff = _assets.fxFirefly as WatchUi.BitmapResource;
            var bob = (_animTick % 2 == 0) ? 0 : -3;
            dc.drawBitmap(96, 174 + bob, ff);
            dc.drawBitmap(276, 186 - bob, ff);
            if (_animTick % 3 != 2) {
                dc.drawBitmap(138, 240 + bob, ff);
            }
        }

        // Signature Night Sleep Zzz floating gently above Mochi
        var isSleepingNight = (pose == FrogLogic.POSE_SLEEP) && (scene == FrogLogic.SCENE_MOONLIT || FrogLogic.isNightPeriod(clock.hour));
        if (showSleepZ && isSleepingNight && _assets.fxSleepZSm != null && _assets.fxSleepZLg != null) {
            var step = _animTick % 6;
            var zSm = _assets.fxSleepZSm as WatchUi.BitmapResource;
            var zLg = _assets.fxSleepZLg as WatchUi.BitmapResource;
            if (step >= 1 && step <= 4) {
                dc.drawBitmap(222 + step * 3, 216 - step * 6, zSm);
            }
            if (step >= 2 && step <= 5) {
                dc.drawBitmap(240 + (step - 2) * 3, 189 - (step - 2) * 6, zLg);
            }
        }
    }

    private function _renderMinimalLayout(
        dc as Dc,
        cx as Number,
        timeStr as String,
        dateStr as String,
        showDate as Boolean,
        pose as Number,
        frameIdx as Number,
        m1 as Number,
        snap as Dictionary<Symbol, Object?>,
        goalReached as Boolean
    ) as Void {
        dc.setColor(0x121916, 0x121916);
        dc.clear();

        // Cozy minimal lily pad under Mochi
        dc.setColor(0x26352D, Graphics.COLOR_TRANSPARENT);
        dc.fillEllipse(cx, 315, 96, 22);
        dc.setColor(0x496C46, Graphics.COLOR_TRANSPARENT);
        dc.fillEllipse(cx, 312, 86, 17);
        dc.setColor(0x668B55, Graphics.COLOR_TRANSPARENT);
        dc.fillEllipse(cx, 309, 70, 12);

        if (showDate) {
            _drawPlainText(dc, cx, 69, _assets.labelFont, dateStr, 0xB6C8AE);
        }
        _drawShadowText(dc, cx, 108, _assets.timeFont, timeStr, 0xF0E3BD, 0x0A0E0C);
        _drawMochi(dc, cx, 236, pose, frameIdx);
        _drawMetricsBar(dc, cx, 324, m1, FrogLogic.METRIC_NONE, snap, goalReached, 0xF0E3BD, 0x0A0E0C, false);
    }

    private function _drawMochi(dc as Dc, cx as Number, y as Number, pose as Number, frameIdx as Number) as Void {
        var spr = _assets.getPoseFrame(pose, frameIdx);
        if (spr == null) {
            return;
        }
        var x = (pose == FrogLogic.POSE_FISH) ? (cx - 45) : (cx - spr.getWidth() / 2);
        dc.drawBitmap(x, y, spr);
    }

    private function _drawBatteryTop(dc as Dc, cx as Number, y as Number, batPct as Number?, batStr as String, fgCol as Number, shadowCol as Number) as Void {
        var icon = _assets.getBatteryIcon(batPct);
        var font = _assets.labelFont;
        if (icon == null || font == null) {
            return;
        }
        var tw = dc.getTextWidthInPixels(batStr, font);
        var totalW = icon.getWidth() + 6 + tw;
        var x0 = cx - totalW / 2;
        dc.drawBitmap(x0, y, icon);
        dc.setColor(shadowCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x0 + icon.getWidth() + 9, y + 3, font, batStr, Graphics.TEXT_JUSTIFY_LEFT);
        dc.setColor(fgCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x0 + icon.getWidth() + 6, y, font, batStr, Graphics.TEXT_JUSTIFY_LEFT);
    }

    private function _drawMetricsBar(
        dc as Dc,
        cx as Number,
        y as Number,
        m1 as Number,
        m2 as Number,
        snap as Dictionary<Symbol, Object?>,
        goalReached as Boolean,
        fgCol as Number,
        shadowCol as Number,
        allowTwo as Boolean
    ) as Void {
        var font = _assets.labelFont;
        if (font == null) {
            return;
        }
        var show1 = (m1 != FrogLogic.METRIC_NONE);
        var show2 = allowTwo && (m2 != FrogLogic.METRIC_NONE);
        if (!show1 && !show2) {
            return;
        }

        var batPct = snap[:battery] as Number?;
        if (show1 && !show2) {
            var s1 = FrogLogic.formatMetricValue(m1, snap);
            var i1 = _assets.getMetricIcon(m1, goalReached, batPct);
            var w1 = _measureMetricWidth(dc, i1, s1, font);
            _drawSingleMetric(dc, cx - w1 / 2, y, i1, s1, font, fgCol, shadowCol);
            return;
        }
        if (!show1 && show2) {
            var s2Only = FrogLogic.formatMetricValue(m2, snap);
            var i2Only = _assets.getMetricIcon(m2, goalReached, batPct);
            var w2Only = _measureMetricWidth(dc, i2Only, s2Only, font);
            _drawSingleMetric(dc, cx - w2Only / 2, y, i2Only, s2Only, font, fgCol, shadowCol);
            return;
        }

        var str1 = FrogLogic.formatMetricValue(m1, snap);
        var str2 = FrogLogic.formatMetricValue(m2, snap);
        var ico1 = _assets.getMetricIcon(m1, goalReached, batPct);
        var ico2 = _assets.getMetricIcon(m2, goalReached, batPct);
        var wm1 = _measureMetricWidth(dc, ico1, str1, font);
        var wm2 = _measureMetricWidth(dc, ico2, str2, font);
        var gap = 18;
        var xStart = cx - (wm1 + gap + wm2) / 2;

        _drawSingleMetric(dc, xStart, y, ico1, str1, font, fgCol, shadowCol);
        _drawSingleMetric(dc, xStart + wm1 + gap, y, ico2, str2, font, fgCol, shadowCol);
    }

    private function _measureMetricWidth(dc as Dc, icon as WatchUi.BitmapResource?, text as String, font as WatchUi.FontResource) as Number {
        var iw = (icon != null) ? (icon.getWidth() + 6) : 0;
        return iw + dc.getTextWidthInPixels(text, font);
    }

    private function _drawSingleMetric(
        dc as Dc,
        x as Number,
        y as Number,
        icon as WatchUi.BitmapResource?,
        text as String,
        font as WatchUi.FontResource,
        fgCol as Number,
        shadowCol as Number
    ) as Void {
        var tx = x;
        if (icon != null) {
            var iy = y + (30 - icon.getHeight()) / 2;
            dc.drawBitmap(x, iy, icon);
            tx = x + icon.getWidth() + 6;
        }
        dc.setColor(shadowCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(tx + 3, y + 9, font, text, Graphics.TEXT_JUSTIFY_LEFT);
        dc.setColor(fgCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(tx, y + 6, font, text, Graphics.TEXT_JUSTIFY_LEFT);
    }

    private function _drawOutlinedText(dc as Dc, cx as Number, y as Number, font as WatchUi.FontResource?, text as String, fgCol as Number, outCol as Number) as Void {
        if (font == null) {
            return;
        }
        dc.setColor(outCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx - 3, y, font, text, Graphics.TEXT_JUSTIFY_CENTER);
        dc.drawText(cx + 3, y, font, text, Graphics.TEXT_JUSTIFY_CENTER);
        dc.drawText(cx, y - 3, font, text, Graphics.TEXT_JUSTIFY_CENTER);
        dc.drawText(cx, y + 3, font, text, Graphics.TEXT_JUSTIFY_CENTER);
        dc.drawText(cx + 3, y + 3, font, text, Graphics.TEXT_JUSTIFY_CENTER);
        dc.setColor(fgCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx, y, font, text, Graphics.TEXT_JUSTIFY_CENTER);
    }

    private function _drawShadowText(dc as Dc, cx as Number, y as Number, font as WatchUi.FontResource?, text as String, fgCol as Number, shadowCol as Number) as Void {
        if (font == null) {
            return;
        }
        dc.setColor(shadowCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx + 3, y + 3, font, text, Graphics.TEXT_JUSTIFY_CENTER);
        dc.setColor(fgCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx, y, font, text, Graphics.TEXT_JUSTIFY_CENTER);
    }

    private function _drawPlainText(dc as Dc, cx as Number, y as Number, font as WatchUi.FontResource?, text as String, fgCol as Number) as Void {
        if (font == null) {
            return;
        }
        dc.setColor(fgCol, Graphics.COLOR_TRANSPARENT);
        dc.drawText(cx, y, font, text, Graphics.TEXT_JUSTIFY_CENTER);
    }
}
