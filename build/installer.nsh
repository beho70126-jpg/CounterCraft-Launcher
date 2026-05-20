; Custom NSIS macros for electron-builder
;
; - Pre-fill default install directory to C:\CounterCraftLauncher
; - Auto-create per-machine install
; - User can still change the path on the "Choose install location" page

!macro preInit
  SetRegView 64
  WriteRegExpandStr HKLM "${INSTALL_REGISTRY_KEY}" InstallLocation "C:\CounterCraftLauncher"
  WriteRegExpandStr HKCU "${INSTALL_REGISTRY_KEY}" InstallLocation "C:\CounterCraftLauncher"
  SetRegView 32
  WriteRegExpandStr HKLM "${INSTALL_REGISTRY_KEY}" InstallLocation "C:\CounterCraftLauncher"
  WriteRegExpandStr HKCU "${INSTALL_REGISTRY_KEY}" InstallLocation "C:\CounterCraftLauncher"
!macroend
