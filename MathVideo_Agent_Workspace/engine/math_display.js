// Shared by MathSketch and MathVideo. Never infer the grouping of a/b+c.
function checkDisplaySource(source, math = false) {
  const compact = source.replace(/[\s\p{P}\p{S}]/gu, '');
  if (/思路独立|画面纯净|结论一致|严格几何推导与验算/.test(compact))
    throw Error('请移除制作口号，保留数学内容');
  const symbols = math ? source : source.replace(/\b[AB][0-5]\b/g, '');
  if (/[\u2080-\u209c]/u.test(source) || (!math && /[_^]/.test(source)) ||
      /(?:^|[^A-Za-z\\])[A-Za-z]\d/.test(symbols))
    throw Error('下标请放入公式，例如 $a_{1}$、$V_{\\text{水}}$：' + source);
  if (/[A-Za-z](?:排水|容器|物体|浸入|初始|剩余|水|底|容|总|物|甲|乙)(?=$|[\s，。、：；=+\-×÷≤≥)]|[为是的与和])/u.test(source))
    throw Error('请确认中文是否为下标，使用 V_{\\text{水}} 或将变量与正文分开：' + source);
  if (/教材配套|教材出版级|精讲|配套讲解|配套教学动画/.test(source))
    throw Error('请移除宣传字样，只写数学内容：' + source);
  const slash = math ? /[\/／⁄∕]|\\(?:nicefrac|sfrac|slash)\b/ :
    /[0-9a-zA-Z)}\]]\s*[\/／⁄∕]\s*[-+({a-zA-Z0-9\\]/;
  if (slash.test(source) || /[¼½¾⅐-⅞]/.test(source))
    throw Error('请用上下分式明确分子和分母，例如 $\\dfrac{1}{2}$：' + source);
}

function renderFormula(tex, options = {}) {
  checkDisplaySource(tex, true);
  // Keep the base and its script in the same math list. KaTeX determines
  // script size and baseline, including inside fractions and nested scripts.
  tex = tex.replace(/_\s*\{\s*([\p{Script=Han}]+)\s*\}/gu, '_{\\text{$1}}')
           .replace(/_\s*([\p{Script=Han}]+)/gu, '_{\\text{$1}}')
           .replace(/_\s*(\d+)/g, '_{$1}');
  if (/_\s*(?:\\text|\\mathrm)\s*\{/.test(tex))
    throw Error('请将完整下标放入花括号，例如 V_{\\text{水}}');
  return katex.renderToString(tex, {...options, throwOnError:true});
}

function renderMixedText(container, source = '') {
  container.replaceChildren();
  const parts = (source || '').split('$');
  if (parts.length % 2 === 0) throw Error('公式分隔符未配对：' + source);
  parts.forEach((part, i) => {
    if (!part) return;
    if (i % 2) {
      const span = document.createElement('span');
      span.className = 'inline-math';
      span.innerHTML = renderFormula(part);
      container.append(span);
    } else {
      checkDisplaySource(part);
      container.append(document.createTextNode(part));
    }
  });
}
