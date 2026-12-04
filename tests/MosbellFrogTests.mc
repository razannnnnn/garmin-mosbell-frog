import Toybox.Lang;
import Toybox.Test;

(:test)
function testAutoSceneSchedule(logger as Test.Logger) as Boolean {
    Test.assertEqual(FrogLogic.SCENE_MISTY, FrogLogic.resolveScene(5, FrogLogic.MODE_AUTO, 0));
    Test.assertEqual(FrogLogic.SCENE_MISTY, FrogLogic.resolveScene(7, FrogLogic.MODE_AUTO, 0));
    Test.assertEqual(FrogLogic.SCENE_SUNNY, FrogLogic.resolveScene(8, FrogLogic.MODE_AUTO, 0));
    Test.assertEqual(FrogLogic.SCENE_SUNNY, FrogLogic.resolveScene(13, FrogLogic.MODE_AUTO, 0));
    Test.assertEqual(FrogLogic.SCENE_AFTERNOON, FrogLogic.resolveScene(15, FrogLogic.MODE_AUTO, 0));
    Test.assertEqual(FrogLogic.SCENE_SUNSET, FrogLogic.resolveScene(19, FrogLogic.MODE_AUTO, 0));
    Test.assertEqual(FrogLogic.SCENE_MOONLIT, FrogLogic.resolveScene(21, FrogLogic.MODE_AUTO, 0));
    Test.assertEqual(FrogLogic.SCENE_MOONLIT, FrogLogic.resolveScene(2, FrogLogic.MODE_AUTO, 0));
    return true;
}

(:test)
function testManualSceneAndClamp(logger as Test.Logger) as Boolean {
    Test.assertEqual(FrogLogic.SCENE_SUNSET, FrogLogic.resolveScene(9, FrogLogic.MODE_MANUAL, FrogLogic.SCENE_SUNSET));
    Test.assertEqual(FrogLogic.SCENE_MISTY, FrogLogic.resolveScene(23, FrogLogic.MODE_MANUAL, -5));
    Test.assertEqual(FrogLogic.SCENE_MOONLIT, FrogLogic.resolveScene(10, FrogLogic.MODE_MANUAL, 99));
    return true;
}

(:test)
function testCharacterPoseResolution(logger as Test.Logger) as Boolean {
    // Time-based poses
    Test.assertEqual(FrogLogic.POSE_WAKE, FrogLogic.resolvePose(6, 15, true, FrogLogic.SCENE_MISTY, false));
    Test.assertEqual(FrogLogic.POSE_IDLE, FrogLogic.resolvePose(10, 15, true, FrogLogic.SCENE_SUNNY, false));
    Test.assertEqual(FrogLogic.POSE_SLEEP, FrogLogic.resolvePose(13, 20, true, FrogLogic.SCENE_SUNNY, false));
    Test.assertEqual(FrogLogic.POSE_HOP, FrogLogic.resolvePose(16, 15, true, FrogLogic.SCENE_AFTERNOON, false));
    Test.assertEqual(FrogLogic.POSE_FISH, FrogLogic.resolvePose(19, 5, true, FrogLogic.SCENE_SUNSET, false));
    Test.assertEqual(FrogLogic.POSE_SLEEP, FrogLogic.resolvePose(22, 45, true, FrogLogic.SCENE_MOONLIT, false));
    // Goal milestone happy celebration
    Test.assertEqual(FrogLogic.POSE_HAPPY, FrogLogic.resolvePose(10, 20, true, FrogLogic.SCENE_SUNNY, true));
    // Manual character off follows scene directly
    Test.assertEqual(FrogLogic.POSE_IDLE, FrogLogic.resolvePose(22, 0, false, FrogLogic.SCENE_SUNNY, false));
    Test.assertEqual(FrogLogic.POSE_SLEEP, FrogLogic.resolvePose(10, 0, false, FrogLogic.SCENE_MOONLIT, false));
    return true;
}

(:test)
function testAodShiftDeterminism(logger as Test.Logger) as Boolean {
    var s0 = FrogLogic.getAodShift(0);
    var s1 = FrogLogic.getAodShift(1);
    var s8 = FrogLogic.getAodShift(8);
    Test.assertEqual(s0[0], s8[0]);
    Test.assertEqual(s0[1], s8[1]);
    Test.assert(s0[0] != s1[0] || s0[1] != s1[1]);
    Test.assert(s1[0] >= -3 && s1[0] <= 3);
    Test.assert(s1[1] >= -3 && s1[1] <= 3);
    return true;
}

(:test)
function testFormattingAndNullSafety(logger as Test.Logger) as Boolean {
    Test.assertEqual("00:05", FrogLogic.formatTime(0, 5, true));
    Test.assertEqual("12:05", FrogLogic.formatTime(0, 5, false));
    Test.assertEqual("01:30", FrogLogic.formatTime(13, 30, false));
    Test.assertEqual("FRI 04 DEC", FrogLogic.formatDate(6, 4, 12, false));
    Test.assertEqual("JUM 04 DES", FrogLogic.formatDate(6, 4, 12, true));
    Test.assertEqual("MIN 01 MEI", FrogLogic.formatDate(1, 1, 5, true));
    Test.assertEqual("SEN 17 AGU", FrogLogic.formatDate(2, 17, 8, true));
    Test.assertEqual("RAB 28 OKT", FrogLogic.formatDate(4, 28, 10, true));

    var nullSnap = { :steps => null, :hr => null, :calories => null, :battery => null } as Dictionary<Symbol, Object?>;
    Test.assertEqual("--", FrogLogic.formatMetricValue(FrogLogic.METRIC_STEPS, nullSnap));
    Test.assertEqual("--", FrogLogic.formatMetricValue(FrogLogic.METRIC_HR, nullSnap));
    Test.assertEqual("--", FrogLogic.formatMetricValue(FrogLogic.METRIC_CALORIES, nullSnap));
    Test.assertEqual("--", FrogLogic.formatMetricValue(FrogLogic.METRIC_BATTERY, nullSnap));

    var okSnap = { :steps => 8420, :hr => 72, :calories => 1950, :battery => 86 } as Dictionary<Symbol, Object?>;
    Test.assertEqual("8420", FrogLogic.formatMetricValue(FrogLogic.METRIC_STEPS, okSnap));
    Test.assertEqual("72", FrogLogic.formatMetricValue(FrogLogic.METRIC_HR, okSnap));
    Test.assertEqual("1950", FrogLogic.formatMetricValue(FrogLogic.METRIC_CALORIES, okSnap));
    Test.assertEqual("86%", FrogLogic.formatMetricValue(FrogLogic.METRIC_BATTERY, okSnap));
    return true;
}

(:test)
function testBatteryColorBands(logger as Test.Logger) as Boolean {
    Test.assertEqual(FrogLogic.BATTERY_LOW, FrogLogic.batteryLevel(null));
    Test.assertEqual(FrogLogic.BATTERY_LOW, FrogLogic.batteryLevel(0));
    Test.assertEqual(FrogLogic.BATTERY_LOW, FrogLogic.batteryLevel(30));
    Test.assertEqual(FrogLogic.BATTERY_MID, FrogLogic.batteryLevel(31));
    Test.assertEqual(FrogLogic.BATTERY_MID, FrogLogic.batteryLevel(40));
    Test.assertEqual(FrogLogic.BATTERY_MID, FrogLogic.batteryLevel(60));
    Test.assertEqual(FrogLogic.BATTERY_MID, FrogLogic.batteryLevel(69));
    Test.assertEqual(FrogLogic.BATTERY_HIGH, FrogLogic.batteryLevel(70));
    Test.assertEqual(FrogLogic.BATTERY_HIGH, FrogLogic.batteryLevel(100));
    return true;
}
