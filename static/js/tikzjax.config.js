(() => {
  const scriptUrl = document.currentScript?.src || window.location.href;
  const assetReference = window.BC_TIKZJAX_ASSET_REF;
  const assetBaseUrl = assetReference
    ? new URL('.', new URL(assetReference, window.location.origin)).href
    : new URL('../vendor/tikzjax/', scriptUrl).href;

  window.TikzJaxOptions = {
    assetBaseUrl,
    workerMode: 'direct',
    renderTimeout: 15000,
    maxRetries: 0,
    restartWorkerOnFail: true,
    workerPool: {
      enabled: true,
      maxWorkers: 2,
      reserveCpuCores: 1,
      useDeviceMemory: true,
    },
    tex: {
      texPackages: { circuitikz: '' },
    },
    theme: {
      selector: 'html',
      attribute: 'data-theme',
      darkValue: 'dark',
      lightValue: 'light',
      lightBackgroundColor: '#fffefa',
      lightTextColor: '#172f40',
      darkBackgroundColor: '#182b38',
      darkTextColor: '#f0eee6',
    },
  };
})();
