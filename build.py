"""Build ClipboardHistory.exe with PyInstaller."""
import PyInstaller.__main__
import os

sep = ";" if os.name == "nt" else ":"

PyInstaller.__main__.run(
    [
        "src/main.py",
        "--name=ClipboardHistory",
        "--onefile",
        "--windowed",
        "--clean",
        "--noconfirm",
        f"--add-data=resources/app.png{sep}resources",
        "--icon=resources/cat.ico",
        # Only collect Qt modules we actually use
        "--hidden-import=PySide6.QtCore",
        "--hidden-import=PySide6.QtGui",
        "--hidden-import=PySide6.QtWidgets",
        "--hidden-import=keyboard",
        # Exclude heavy unused Qt modules
        "--exclude-module=PySide6.QtWebEngine",
        "--exclude-module=PySide6.QtWebEngineCore",
        "--exclude-module=PySide6.QtWebChannel",
        "--exclude-module=PySide6.QtWebSockets",
        "--exclude-module=PySide6.Qt3DAnimation",
        "--exclude-module=PySide6.Qt3DCore",
        "--exclude-module=PySide6.Qt3DExtras",
        "--exclude-module=PySide6.Qt3DInput",
        "--exclude-module=PySide6.Qt3DLogic",
        "--exclude-module=PySide6.Qt3DRender",
        "--exclude-module=PySide6.QtMultimedia",
        "--exclude-module=PySide6.QtMultimediaWidgets",
        "--exclude-module=PySide6.QtCharts",
        "--exclude-module=PySide6.QtDataVisualization",
        "--exclude-module=PySide6.QtSpatialAudio",
        "--exclude-module=PySide6.QtBluetooth",
        "--exclude-module=PySide6.QtNfc",
        "--exclude-module=PySide6.QtSensors",
        "--exclude-module=PySide6.QtSerialPort",
        "--exclude-module=PySide6.QtTextToSpeech",
        "--exclude-module=PySide6.QtNetwork",
        "--exclude-module=PySide6.QtQml",
        "--exclude-module=PySide6.QtQuick",
        "--exclude-module=PySide6.QtQuickWidgets",
        "--exclude-module=PySide6.QtSql",
        "--exclude-module=PySide6.QtTest",
        "--exclude-module=PySide6.QtXml",
        "--exclude-module=PySide6.QtHelp",
        "--exclude-module=PySide6.QtLocation",
        "--exclude-module=PySide6.QtPositioning",
        "--exclude-module=PySide6.QtOpenGL",
        "--exclude-module=PySide6.QtOpenGLWidgets",
        "--exclude-module=PySide6.QtPrintSupport",
        "--exclude-module=PySide6.QtSvg",
        "--exclude-module=PySide6.QtSvgWidgets",
        "--exclude-module=PySide6.QtUiTools",
        "--exclude-module=PySide6.QtAxContainer",
        # Exclude large non-Qt packages
        "--exclude-module=numpy",
        "--exclude-module=pandas",
        "--exclude-module=PIL",
        "--exclude-module=cv2",
        "--exclude-module=matplotlib",
    ]
)
