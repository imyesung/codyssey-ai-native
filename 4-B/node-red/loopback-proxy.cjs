// Grist and Qwen run on this computer. Keep local requests out of HTTP proxies.
function withLoopback(value) {
  const hosts = (value || '').split(/[,\s]+/).filter(Boolean);
  if (hosts.includes('*')) return '*';
  return [...new Set([...hosts, 'localhost', '127.0.0.1', '[::1]', '::1'])].join(',');
}

// Node-RED checks npm's setting before the general NO_PROXY setting.
const general = process.env.no_proxy || process.env.NO_PROXY;
const npmRule = process.env.npm_config_no_proxy || process.env.NPM_CONFIG_NO_PROXY || general;
process.env.no_proxy = withLoopback(process.env.no_proxy || general);
process.env.NO_PROXY = withLoopback(process.env.NO_PROXY || general);
process.env.npm_config_no_proxy = withLoopback(npmRule);
process.env.NPM_CONFIG_NO_PROXY = withLoopback(process.env.NPM_CONFIG_NO_PROXY || npmRule);
