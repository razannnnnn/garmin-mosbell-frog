import Toybox.Application;
import Toybox.Lang;
import Toybox.WatchUi;

class MosbellFrogApp extends Application.AppBase {
    private var _view as MosbellFrogView?;

    function initialize() {
        AppBase.initialize();
    }

    function getInitialView() as [Views] or [Views, InputDelegates] {
        _view = new MosbellFrogView();
        return [_view];
    }

    function getSettingsView() as [Views] or [Views, InputDelegates] or Null {
        return [new MosbellSettingsMenu(), new MosbellSettingsDelegate(_view)];
    }

    function onSettingsChanged() as Void {
        if (_view != null) {
            _view.reloadSettings();
        }
        WatchUi.requestUpdate();
    }
}
