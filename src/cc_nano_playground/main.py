from nicegui import app, ui

from cc_nano_playground.app.todos import root

def main () -> None:
    ui.run(root, reload=False)

if __name__ in {"__main__", "__mp_main__"}:
    main()