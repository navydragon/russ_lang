(function () {
  const production = "https://russ.emiit.ru";
  const local = "http://127.0.0.1:8888";
  const exerciseProof = window.assignmentExerciseProof;
  delete window.assignmentExerciseProof;
  window.ANALYZER_CONFIG = {
    apiBaseUrl: exerciseProof
      ? window.location.origin
      : (window.location.protocol === "https:" ? production : local),
    apiBaseUrlLocal: local,
  };

  if (exerciseProof) {
    const fetchResource = window.fetch.bind(window);
    window.fetch = function (resource, options) {
      const url = new URL(resource instanceof Request ? resource.url : resource, location.href);
      if (url.origin !== location.origin || !url.pathname.startsWith("/api/")) {
        return fetchResource(resource, options);
      }
      const request = new Request(resource, options);
      request.headers.set("X-Assignment-Exercise", exerciseProof);
      return fetchResource(request);
    };
  }
})();
