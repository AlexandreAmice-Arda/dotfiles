ObjC.import('AppKit');
var screens = $.NSScreen.screens;
var display = {name: '', inset: 0, width: 0};
for (var i = 0; i < screens.count; i++) {
    var screen = screens.objectAtIndex(i);
    var inset = Math.round(screen.safeAreaInsets.top);
    if (inset > display.inset) {
        var width = screen.frame.size.width -
            screen.auxiliaryTopLeftArea.size.width - screen.auxiliaryTopRightArea.size.width;
        display = {name: ObjC.unwrap(screen.localizedName), inset: inset, width: Math.ceil(width)};
    }
}
JSON.stringify(display);
