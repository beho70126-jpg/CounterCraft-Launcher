const { DistributionAPI } = require('helios-core/common')

const ConfigManager = require('./configmanager')

// TODO: после загрузки distribution.json на GitHub Releases замени URL ниже на свой.
// Пример: https://github.com/beho70126-jpg/mc-launcher-files/releases/download/v1.0.0/distribution.json
exports.REMOTE_DISTRO_URL = 'https://github.com/beho70126-jpg/mc-launcher-files/releases/download/v1.0.0/distribution.json'

// PRODUCTION: лаунчер тянет distribution.json с GitHub Release.
const api = new DistributionAPI(
    ConfigManager.getLauncherDirectory(),
    null, // Injected forcefully by the preloader.
    null, // Injected forcefully by the preloader.
    exports.REMOTE_DISTRO_URL,
    false // devMode
)

exports.DistroAPI = api
