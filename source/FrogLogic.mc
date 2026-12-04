import Toybox.Activity;
import Toybox.ActivityMonitor;
import Toybox.Application.Properties;
import Toybox.Lang;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;

module FrogLogic {
    // Layouts
    const LAYOUT_CLASSIC = 0;
    const LAYOUT_CHAR_FOCUS = 1;
    const LAYOUT_MINIMAL = 2;

    // Scene modes
    const MODE_AUTO = 0;
    const MODE_MANUAL = 1;

    // Scenes
    const SCENE_MISTY = 0;
    const SCENE_SUNNY = 1;
    const SCENE_AFTERNOON = 2;
    const SCENE_SUNSET = 3;
    const SCENE_MOONLIT = 4;

    // Character poses
    const POSE_IDLE = 0;
    const POSE_WAKE = 1;
    const POSE_HOP = 2;
    const POSE_FISH = 3;
    const POSE_SLEEP = 4;
    const POSE_HAPPY = 5;

    // Metrics
    const METRIC_NONE = 0;
    const METRIC_STEPS = 1;
    const METRIC_HR = 2;
    const METRIC_CALORIES = 3;
    const METRIC_BATTERY = 4;

    // Battery color levels
    const BATTERY_LOW = 0;   // 0-30%  (Red)
    const BATTERY_MID = 1;   // 31-69% (Yellow)
    const BATTERY_HIGH = 2;  // 70-100% (Green)

    // Date language modes
    const DATE_LANG_AUTO = 0;
    const DATE_LANG_EN = 1;
    const DATE_LANG_ID = 2;

    const DAYS_EN = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"] as Array<String>;
    const MONTHS_EN = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"] as Array<String>;
    const DAYS_ID = ["MIN", "SEN", "SEL", "RAB", "KAM", "JUM", "SAB"] as Array<String>;
    const MONTHS_ID = ["JAN", "FEB", "MAR", "APR", "MEI", "JUN", "JUL", "AGU", "SEP", "OKT", "NOV", "DES"] as Array<String>;

    // Deterministic 8-position pixel shift (+/-3px) for AMOLED burn-in protection
    const AOD_SHIFT_X = [0, 3, 3, 0, -3, -3, -3, 3] as Array<Number>;
    const AOD_SHIFT_Y = [-3, -3, 0, 3, 3, 0, -3, 3] as Array<Number>;

    function clampInt(val as Number, minVal as Number, maxVal as Number) as Number {
        if (val < minVal) {
            return minVal;
        }
        if (val > maxVal) {
            return maxVal;
        }
        return val;
    }

    function resolveScene(hour as Number, sceneMode as Number, manualScene as Number) as Number {
        if (sceneMode == MODE_MANUAL) {
            return clampInt(manualScene, SCENE_MISTY, SCENE_MOONLIT);
        }
        if (hour >= 5 && hour < 8) {
            return SCENE_MISTY;
        }
        if (hour >= 8 && hour < 15) {
            return SCENE_SUNNY; // Covers Morning (08-11) & Noon Nap (12-14)
        }
        if (hour >= 15 && hour < 18) {
            return SCENE_AFTERNOON;
        }
        if (hour >= 18 && hour < 21) {
            return SCENE_SUNSET;
        }
        return SCENE_MOONLIT;
    }

    function isNightPeriod(hour as Number) as Boolean {
        return hour >= 21 || hour < 5;
    }

    function resolvePose(
        hour as Number,
        minute as Number,
        timeBasedChar as Boolean,
        scene as Number,
        goalReached as Boolean
    ) as Number {
        if (!timeBasedChar) {
            if (scene == SCENE_MOONLIT) {
                return POSE_SLEEP;
            }
            if (scene == SCENE_SUNSET) {
                return POSE_FISH;
            }
            return POSE_IDLE;
        }

        if (isNightPeriod(hour)) {
            return POSE_SLEEP;
        }
        if (hour >= 5 && hour < 8) {
            return POSE_WAKE;
        }
        if (hour >= 12 && hour < 15) {
            return POSE_SLEEP; // Noon nap reusing Sunny Pond
        }
        if (hour >= 18 && hour < 21) {
            return POSE_FISH;
        }
        if (goalReached && (minute % 10) == 0) {
            return POSE_HAPPY;
        }
        if (hour >= 15 && hour < 18) {
            return (minute % 17 == 0) ? POSE_HAPPY : POSE_HOP;
        }
        return POSE_IDLE;
    }

    function getAodShift(minute as Number) as Array<Number> {
        var idx = minute % 8;
        if (idx < 0) {
            idx = 0;
        }
        return [AOD_SHIFT_X[idx], AOD_SHIFT_Y[idx]] as Array<Number>;
    }

    function formatTime(hour as Number, minute as Number, is24Hour as Boolean) as String {
        var displayHour = hour;
        if (!is24Hour) {
            displayHour = hour % 12;
            if (displayHour == 0) {
                displayHour = 12;
            }
        }
        return displayHour.format("%02d") + ":" + minute.format("%02d");
    }

    function isIndonesianDate(dateLang as Number) as Boolean {
        if (dateLang == DATE_LANG_ID) {
            return true;
        }
        if (dateLang == DATE_LANG_EN) {
            return false;
        }
        var defLang = WatchUi.loadResource(Rez.Strings.DefaultDateLang) as String;
        return defLang.equals("id");
    }

    function formatDate(dayOfWeek as Number, day as Number, month as Number, useIndonesian as Boolean) as String {
        var dIdx = clampInt(dayOfWeek - 1, 0, 6);
        var mIdx = clampInt(month - 1, 0, 11);
        var dName = useIndonesian ? DAYS_ID[dIdx] : DAYS_EN[dIdx];
        var mName = useIndonesian ? MONTHS_ID[mIdx] : MONTHS_EN[mIdx];
        return dName + " " + day.format("%02d") + " " + mName;
    }

    function formatDateNow(dateLang as Number) as String {
        var info = Gregorian.info(Time.now(), Time.FORMAT_SHORT);
        return formatDate(info.day_of_week as Number, info.day as Number, info.month as Number, isIndonesianDate(dateLang));
    }

    function readSafePropNumber(key as String, fallback as Number, minVal as Number, maxVal as Number) as Number {
        try {
            var raw = Properties.getValue(key);
            if (raw instanceof Number) {
                return clampInt(raw as Number, minVal, maxVal);
            }
        } catch (ex) {
        }
        return fallback;
    }

    function readSafePropBool(key as String, fallback as Boolean) as Boolean {
        try {
            var raw = Properties.getValue(key);
            if (raw instanceof Boolean) {
                return raw as Boolean;
            }
        } catch (ex) {
        }
        return fallback;
    }

    function loadSettings() as Dictionary<Symbol, Object> {
        return {
            :layoutMode => readSafePropNumber("layoutMode", LAYOUT_CLASSIC, LAYOUT_CLASSIC, LAYOUT_MINIMAL),
            :sceneMode => readSafePropNumber("sceneMode", MODE_AUTO, MODE_AUTO, MODE_MANUAL),
            :manualScene => readSafePropNumber("manualScene", SCENE_SUNNY, SCENE_MISTY, SCENE_MOONLIT),
            :timeBasedChar => readSafePropBool("timeBasedChar", true),
            :nightSleepZ => readSafePropBool("nightSleepZ", true),
            :ambientFx => readSafePropBool("ambientFx", true),
            :metric1 => readSafePropNumber("metric1", METRIC_STEPS, METRIC_NONE, METRIC_BATTERY),
            :metric2 => readSafePropNumber("metric2", METRIC_HR, METRIC_NONE, METRIC_BATTERY),
            :showDate => readSafePropBool("showDate", true),
            :dateLang => readSafePropNumber("dateLang", DATE_LANG_AUTO, DATE_LANG_AUTO, DATE_LANG_ID),
        };
    }

    function readHeartRateSafe() as Number? {
        var actInfo = Activity.getActivityInfo();
        if (actInfo != null && actInfo.currentHeartRate != null) {
            return actInfo.currentHeartRate;
        }
        if (ActivityMonitor has :getHeartRateHistory) {
            var iter = ActivityMonitor.getHeartRateHistory(1, true);
            if (iter != null) {
                var sample = iter.next();
                if (sample != null && sample.heartRate != ActivityMonitor.INVALID_HR_SAMPLE) {
                    return sample.heartRate;
                }
            }
        }
        return null;
    }

    function readSensorSnapshot() as Dictionary<Symbol, Object?> {
        var steps = null;
        var stepGoal = null;
        var calories = null;

        var info = ActivityMonitor.getInfo();
        if (info != null) {
            steps = info.steps;
            stepGoal = info.stepGoal;
            calories = info.calories;
        }

        var battery = System.getSystemStats().battery.toNumber();
        var hr = readHeartRateSafe();
        var goalReached = (steps != null && stepGoal != null && stepGoal > 0 && steps >= stepGoal);

        return {
            :steps => steps,
            :stepGoal => stepGoal,
            :calories => calories,
            :hr => hr,
            :battery => battery,
            :goalReached => goalReached,
        };
    }

    function batteryLevel(pct as Number?) as Number {
        if (pct == null || pct <= 30) {
            return BATTERY_LOW;
        }
        if (pct < 70) {
            return BATTERY_MID;
        }
        return BATTERY_HIGH;
    }

    function formatMetricValue(metricType as Number, snap as Dictionary<Symbol, Object?>) as String {
        if (metricType == METRIC_STEPS) {
            var s = snap[:steps];
            return (s instanceof Number) ? (s as Number).format("%d") : "--";
        }
        if (metricType == METRIC_HR) {
            var h = snap[:hr];
            return (h instanceof Number) ? (h as Number).format("%d") : "--";
        }
        if (metricType == METRIC_CALORIES) {
            var c = snap[:calories];
            return (c instanceof Number) ? (c as Number).format("%d") : "--";
        }
        if (metricType == METRIC_BATTERY) {
            var b = snap[:battery];
            return (b instanceof Number) ? (b as Number).format("%d") + "%" : "--";
        }
        return "";
    }
}
