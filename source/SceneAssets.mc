import Toybox.Lang;
import Toybox.WatchUi;

// Lazy resource manager: keeps only 1 active background and 1 active 2-frame pose
// in RAM at a time so FR165 (128 KB heap) stays well below memory limits.
class SceneAssets {
    var timeFont as WatchUi.FontResource?;
    var timeAodFont as WatchUi.FontResource?;
    var labelFont as WatchUi.FontResource?;

    var iconShoeSteps as WatchUi.BitmapResource?;
    var iconShoeBlaze as WatchUi.BitmapResource?;
    var iconHeart as WatchUi.BitmapResource?;
    var iconFireCal as WatchUi.BitmapResource?;
    var iconBatteryLow as WatchUi.BitmapResource?;
    var iconBatteryMid as WatchUi.BitmapResource?;
    var iconBatteryHigh as WatchUi.BitmapResource?;

    var fxSleepZSm as WatchUi.BitmapResource?;
    var fxSleepZLg as WatchUi.BitmapResource?;
    var fxFirefly as WatchUi.BitmapResource?;

    private var _loadedScene as Number = -1;
    private var _bgBitmap as WatchUi.BitmapResource?;

    private var _loadedPose as Number = -1;
    private var _pose0 as WatchUi.BitmapResource?;
    private var _pose1 as WatchUi.BitmapResource?;

    function initialize() {
    }

    function loadCommon() as Void {
        if (timeFont == null) {
            timeFont = WatchUi.loadResource(Rez.Fonts.MosbellTimeFont) as WatchUi.FontResource;
            timeAodFont = WatchUi.loadResource(Rez.Fonts.MosbellTimeAodFont) as WatchUi.FontResource;
            labelFont = WatchUi.loadResource(Rez.Fonts.MosbellLabelFont) as WatchUi.FontResource;

            iconShoeSteps = WatchUi.loadResource(Rez.Drawables.IconShoeSteps) as WatchUi.BitmapResource;
            iconShoeBlaze = WatchUi.loadResource(Rez.Drawables.IconShoeBlaze) as WatchUi.BitmapResource;
            iconHeart = WatchUi.loadResource(Rez.Drawables.IconHeart) as WatchUi.BitmapResource;
            iconFireCal = WatchUi.loadResource(Rez.Drawables.IconFireCal) as WatchUi.BitmapResource;
            iconBatteryLow = WatchUi.loadResource(Rez.Drawables.IconBatteryLow) as WatchUi.BitmapResource;
            iconBatteryMid = WatchUi.loadResource(Rez.Drawables.IconBatteryMid) as WatchUi.BitmapResource;
            iconBatteryHigh = WatchUi.loadResource(Rez.Drawables.IconBatteryHigh) as WatchUi.BitmapResource;

            fxSleepZSm = WatchUi.loadResource(Rez.Drawables.FxSleepZSm) as WatchUi.BitmapResource;
            fxSleepZLg = WatchUi.loadResource(Rez.Drawables.FxSleepZLg) as WatchUi.BitmapResource;
            fxFirefly = WatchUi.loadResource(Rez.Drawables.FxFirefly) as WatchUi.BitmapResource;
        }
    }

    function getBackground(scene as Number) as WatchUi.BitmapResource? {
        if (_loadedScene == scene && _bgBitmap != null) {
            return _bgBitmap;
        }
        // Release previous scene before allocating the next one
        _bgBitmap = null;
        _loadedScene = scene;

        if (scene == FrogLogic.SCENE_MISTY) {
            _bgBitmap = WatchUi.loadResource(Rez.Drawables.BgMistyMorning) as WatchUi.BitmapResource;
        } else if (scene == FrogLogic.SCENE_SUNNY) {
            _bgBitmap = WatchUi.loadResource(Rez.Drawables.BgSunnyPond) as WatchUi.BitmapResource;
        } else if (scene == FrogLogic.SCENE_AFTERNOON) {
            _bgBitmap = WatchUi.loadResource(Rez.Drawables.BgAfternoonGarden) as WatchUi.BitmapResource;
        } else if (scene == FrogLogic.SCENE_SUNSET) {
            _bgBitmap = WatchUi.loadResource(Rez.Drawables.BgSunsetDock) as WatchUi.BitmapResource;
        } else {
            _bgBitmap = WatchUi.loadResource(Rez.Drawables.BgMoonlitPond) as WatchUi.BitmapResource;
        }
        return _bgBitmap;
    }

    function releaseBackground() as Void {
        _bgBitmap = null;
        _loadedScene = -1;
    }

    function getPoseFrame(pose as Number, frameIdx as Number) as WatchUi.BitmapResource? {
        if (_loadedPose != pose || _pose0 == null || _pose1 == null) {
            _pose0 = null;
            _pose1 = null;
            _loadedPose = pose;

            if (pose == FrogLogic.POSE_WAKE) {
                _pose0 = WatchUi.loadResource(Rez.Drawables.MochiWake0) as WatchUi.BitmapResource;
                _pose1 = WatchUi.loadResource(Rez.Drawables.MochiWake1) as WatchUi.BitmapResource;
            } else if (pose == FrogLogic.POSE_HOP) {
                _pose0 = WatchUi.loadResource(Rez.Drawables.MochiHop0) as WatchUi.BitmapResource;
                _pose1 = WatchUi.loadResource(Rez.Drawables.MochiHop1) as WatchUi.BitmapResource;
            } else if (pose == FrogLogic.POSE_FISH) {
                _pose0 = WatchUi.loadResource(Rez.Drawables.MochiFish0) as WatchUi.BitmapResource;
                _pose1 = WatchUi.loadResource(Rez.Drawables.MochiFish1) as WatchUi.BitmapResource;
            } else if (pose == FrogLogic.POSE_SLEEP) {
                _pose0 = WatchUi.loadResource(Rez.Drawables.MochiSleep0) as WatchUi.BitmapResource;
                _pose1 = WatchUi.loadResource(Rez.Drawables.MochiSleep1) as WatchUi.BitmapResource;
            } else if (pose == FrogLogic.POSE_HAPPY) {
                _pose0 = WatchUi.loadResource(Rez.Drawables.MochiHappy0) as WatchUi.BitmapResource;
                _pose1 = WatchUi.loadResource(Rez.Drawables.MochiHappy1) as WatchUi.BitmapResource;
            } else {
                _pose0 = WatchUi.loadResource(Rez.Drawables.MochiIdle0) as WatchUi.BitmapResource;
                _pose1 = WatchUi.loadResource(Rez.Drawables.MochiIdle1) as WatchUi.BitmapResource;
            }
        }
        return (frameIdx == 0) ? _pose0 : _pose1;
    }

    function getBatteryIcon(pct as Number?) as WatchUi.BitmapResource? {
        var lvl = FrogLogic.batteryLevel(pct);
        if (lvl == FrogLogic.BATTERY_LOW) {
            return iconBatteryLow;
        }
        if (lvl == FrogLogic.BATTERY_MID) {
            return iconBatteryMid;
        }
        return iconBatteryHigh;
    }

    function getMetricIcon(metricType as Number, goalReached as Boolean, batteryPct as Number?) as WatchUi.BitmapResource? {
        if (metricType == FrogLogic.METRIC_STEPS) {
            return goalReached ? iconShoeBlaze : iconShoeSteps;
        }
        if (metricType == FrogLogic.METRIC_HR) {
            return iconHeart;
        }
        if (metricType == FrogLogic.METRIC_CALORIES) {
            return iconFireCal;
        }
        if (metricType == FrogLogic.METRIC_BATTERY) {
            return getBatteryIcon(batteryPct);
        }
        return null;
    }
}
