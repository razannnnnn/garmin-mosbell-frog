import Toybox.Application.Properties;
import Toybox.Lang;
import Toybox.WatchUi;

class MosbellSettingsMenu extends WatchUi.Menu2 {
    function initialize() {
        Menu2.initialize({ :title => WatchUi.loadResource(Rez.Strings.MenuTitle) as String });
        var cfg = FrogLogic.loadSettings();

        addItem(new WatchUi.MenuItem(
            WatchUi.loadResource(Rez.Strings.SetLayout) as String,
            MosbellSettingsHelper.layoutLabel(cfg[:layoutMode] as Number),
            :layoutMode, null
        ));
        addItem(new WatchUi.MenuItem(
            WatchUi.loadResource(Rez.Strings.SetSceneMode) as String,
            MosbellSettingsHelper.sceneModeLabel(cfg[:sceneMode] as Number),
            :sceneMode, null
        ));
        addItem(new WatchUi.MenuItem(
            WatchUi.loadResource(Rez.Strings.SetManualScene) as String,
            MosbellSettingsHelper.sceneLabel(cfg[:manualScene] as Number),
            :manualScene, null
        ));
        addItem(new WatchUi.ToggleMenuItem(
            WatchUi.loadResource(Rez.Strings.SetTimeChar) as String,
            null, :timeBasedChar, cfg[:timeBasedChar] as Boolean, null
        ));
        addItem(new WatchUi.ToggleMenuItem(
            WatchUi.loadResource(Rez.Strings.SetNightZ) as String,
            null, :nightSleepZ, cfg[:nightSleepZ] as Boolean, null
        ));
        addItem(new WatchUi.ToggleMenuItem(
            WatchUi.loadResource(Rez.Strings.SetAmbientFx) as String,
            null, :ambientFx, cfg[:ambientFx] as Boolean, null
        ));
        addItem(new WatchUi.MenuItem(
            WatchUi.loadResource(Rez.Strings.SetMetric1) as String,
            MosbellSettingsHelper.metricLabel(cfg[:metric1] as Number),
            :metric1, null
        ));
        addItem(new WatchUi.MenuItem(
            WatchUi.loadResource(Rez.Strings.SetMetric2) as String,
            MosbellSettingsHelper.metricLabel(cfg[:metric2] as Number),
            :metric2, null
        ));
        addItem(new WatchUi.ToggleMenuItem(
            WatchUi.loadResource(Rez.Strings.SetShowDate) as String,
            null, :showDate, cfg[:showDate] as Boolean, null
        ));
        addItem(new WatchUi.MenuItem(
            WatchUi.loadResource(Rez.Strings.SetDateLang) as String,
            MosbellSettingsHelper.dateLangLabel(cfg[:dateLang] as Number),
            :dateLang, null
        ));
    }
}

class MosbellSettingsDelegate extends WatchUi.Menu2InputDelegate {
    private var _view as MosbellFrogView?;

    function initialize(view as MosbellFrogView?) {
        Menu2InputDelegate.initialize();
        _view = view;
    }

    function onSelect(item as WatchUi.MenuItem) as Void {
        var id = item.getId();
        var cfg = FrogLogic.loadSettings();

        if (id == :layoutMode) {
            var next = ((cfg[:layoutMode] as Number) + 1) % 3;
            Properties.setValue("layoutMode", next);
            item.setSubLabel(MosbellSettingsHelper.layoutLabel(next));
        } else if (id == :sceneMode) {
            var nextMode = ((cfg[:sceneMode] as Number) + 1) % 2;
            Properties.setValue("sceneMode", nextMode);
            item.setSubLabel(MosbellSettingsHelper.sceneModeLabel(nextMode));
        } else if (id == :manualScene) {
            var nextScene = ((cfg[:manualScene] as Number) + 1) % 5;
            Properties.setValue("manualScene", nextScene);
            item.setSubLabel(MosbellSettingsHelper.sceneLabel(nextScene));
        } else if (id == :metric1) {
            var nextM1 = ((cfg[:metric1] as Number) + 1) % 5;
            Properties.setValue("metric1", nextM1);
            item.setSubLabel(MosbellSettingsHelper.metricLabel(nextM1));
        } else if (id == :metric2) {
            var nextM2 = ((cfg[:metric2] as Number) + 1) % 5;
            Properties.setValue("metric2", nextM2);
            item.setSubLabel(MosbellSettingsHelper.metricLabel(nextM2));
        } else if (id == :dateLang) {
            var nextLang = ((cfg[:dateLang] as Number) + 1) % 3;
            Properties.setValue("dateLang", nextLang);
            item.setSubLabel(MosbellSettingsHelper.dateLangLabel(nextLang));
        } else if (item instanceof WatchUi.ToggleMenuItem) {
            var enabled = (item as WatchUi.ToggleMenuItem).isEnabled();
            if (id == :timeBasedChar) {
                Properties.setValue("timeBasedChar", enabled);
            } else if (id == :nightSleepZ) {
                Properties.setValue("nightSleepZ", enabled);
            } else if (id == :ambientFx) {
                Properties.setValue("ambientFx", enabled);
            } else if (id == :showDate) {
                Properties.setValue("showDate", enabled);
            }
        }

        if (_view != null) {
            _view.reloadSettings();
        }
        WatchUi.requestUpdate();
    }

    function onBack() as Void {
        WatchUi.popView(WatchUi.SLIDE_IMMEDIATE);
    }
}

module MosbellSettingsHelper {
    function layoutLabel(v as Number) as String {
        if (v == FrogLogic.LAYOUT_CHAR_FOCUS) {
            return WatchUi.loadResource(Rez.Strings.LayoutCharFocus) as String;
        }
        if (v == FrogLogic.LAYOUT_MINIMAL) {
            return WatchUi.loadResource(Rez.Strings.LayoutMinimal) as String;
        }
        return WatchUi.loadResource(Rez.Strings.LayoutClassic) as String;
    }

    function sceneModeLabel(v as Number) as String {
        return WatchUi.loadResource((v == FrogLogic.MODE_MANUAL) ? Rez.Strings.ModeManual : Rez.Strings.ModeAuto) as String;
    }

    function sceneLabel(v as Number) as String {
        if (v == FrogLogic.SCENE_MISTY) {
            return WatchUi.loadResource(Rez.Strings.SceneMisty) as String;
        }
        if (v == FrogLogic.SCENE_AFTERNOON) {
            return WatchUi.loadResource(Rez.Strings.SceneAfternoon) as String;
        }
        if (v == FrogLogic.SCENE_SUNSET) {
            return WatchUi.loadResource(Rez.Strings.SceneSunset) as String;
        }
        if (v == FrogLogic.SCENE_MOONLIT) {
            return WatchUi.loadResource(Rez.Strings.SceneMoonlit) as String;
        }
        return WatchUi.loadResource(Rez.Strings.SceneSunny) as String;
    }

    function metricLabel(v as Number) as String {
        if (v == FrogLogic.METRIC_STEPS) {
            return WatchUi.loadResource(Rez.Strings.MetricSteps) as String;
        }
        if (v == FrogLogic.METRIC_HR) {
            return WatchUi.loadResource(Rez.Strings.MetricHr) as String;
        }
        if (v == FrogLogic.METRIC_CALORIES) {
            return WatchUi.loadResource(Rez.Strings.MetricCalories) as String;
        }
        if (v == FrogLogic.METRIC_BATTERY) {
            return WatchUi.loadResource(Rez.Strings.MetricBattery) as String;
        }
        return WatchUi.loadResource(Rez.Strings.MetricNone) as String;
    }

    function dateLangLabel(v as Number) as String {
        if (v == FrogLogic.DATE_LANG_EN) {
            return WatchUi.loadResource(Rez.Strings.DateLangEn) as String;
        }
        if (v == FrogLogic.DATE_LANG_ID) {
            return WatchUi.loadResource(Rez.Strings.DateLangId) as String;
        }
        return WatchUi.loadResource(Rez.Strings.DateLangAuto) as String;
    }
}
