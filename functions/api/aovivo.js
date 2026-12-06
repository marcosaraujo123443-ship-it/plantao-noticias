// Jogos de futebol de hoje em todos os campeonatos que a ESPN cobre (ao vivo, mais tarde e encerrados).
// Roda no Cloudflare (Pages Functions): busca o placar geral da ESPN, enxuga para poucos KB e guarda por 20 s,
// para que todos os leitores compartilhem a mesma consulta.  GET /api/aovivo
const NOMES = [
  [/brazilian serie a|brasileir.*s[ée]rie a|campeonato brasileiro/i, "Brasileirão Série A", 1],
  [/brazilian serie b|s[ée]rie b.*bra/i, "Brasileirão Série B", 2],
  [/copa do brazil|copa do brasil/i, "Copa do Brasil", 1],
  [/brazil|brasil|paulista|carioca|mineiro|gaúcho|gaucho/i, null, 3],
  [/libertadores/i, "Libertadores", 1],
  [/sudamericana|sul-americana/i, "Sul-Americana", 2],
  [/uefa champions/i, "Champions League", 2],
  [/uefa europa league/i, "Europa League", 3],
  [/conference league/i, "Conference League", 4],
  [/club world cup|mundial de clubes/i, "Mundial de Clubes", 1],
  [/world cup|copa do mundo/i, "Copa do Mundo", 1],
  [/english premier league|^premier league/i, "Premier League (Inglaterra)", 3],
  [/^laliga$|^laliga,|spanish (la ?liga|primera)/i, "LaLiga (Espanha)", 3],
  [/^serie a$|^serie a,|italian serie a/i, "Serie A (Itália)", 3],
  [/^bundesliga|german bundesliga/i, "Bundesliga (Alemanha)", 3],
  [/ligue 1/i, "Ligue 1 (França)", 3],
  [/liga portugal|portuguese/i, "Liga Portugal", 3],
  [/argentine lpf|argentin.*(primera divisi|liga profesional)/i, "Argentino", 3],
  [/fa cup/i, "Copa da Inglaterra", 4], [/efl cup|carabao/i, "Copa da Liga Inglesa", 4],
  [/copa del rey/i, "Copa do Rei", 4], [/coppa italia/i, "Copa da Itália", 4], [/dfb.?pokal/i, "Copa da Alemanha", 4],
  [/eredivisie/i, "Eredivisie (Holanda)", 5], [/^mls|major league soccer/i, "MLS (EUA)", 5], [/liga mx/i, "Liga MX (México)", 5],
  [/saudi/i, "Saudita", 5], [/efl championship|^championship/i, "Championship (Inglaterra)", 5], [/laliga 2/i, "LaLiga 2 (Espanha)", 6],
  [/italian serie b/i, "Serie B (Itália)", 6], [/2\. bundesliga/i, "2. Bundesliga (Alemanha)", 6], [/turkish/i, "Turco", 6],
  [/colombian/i, "Colombiano", 5], [/chilean/i, "Chileno", 5], [/uruguay|liga auf/i, "Uruguaio", 5], [/paraguay/i, "Paraguaio", 5],
  [/ecuador/i, "Equatoriano", 5], [/bolivian/i, "Boliviano", 6], [/peru/i, "Peruano", 5], [/scottish/i, "Escocês", 6],
  [/greek/i, "Grego", 6], [/russian/i, "Russo", 6], [/austrian/i, "Austríaco", 6], [/belgian|jupiler/i, "Belga", 6],
  [/danish/i, "Dinamarquês", 6], [/norwegian|eliteserien/i, "Norueguês", 6], [/swedish|allsvenskan/i, "Sueco", 6], [/swiss/i, "Suíço", 6],
  [/japanese|j1 league/i, "Japonês", 6], [/k league|korean/i, "Coreano", 6], [/chinese super/i, "Chinês", 6], [/a-league/i, "Australiano", 6],
  [/caf champions/i, "Liga dos Campeões da África", 6], [/caf confederation/i, "Copa das Confederações da CAF", 7],
  [/keuken kampioen/i, "Holandês (2ª divisão)", 7], [/argentine nacional b/i, "Argentino (2ª divisão)", 7], [/argentine primera b/i, "Argentino (3ª divisão)", 8],
  [/concacaf champions/i, "Concacaf Champions", 6], [/concacaf/i, "Concacaf", 7], [/honduran/i, "Hondurenho", 8], [/guatemalan/i, "Guatemalteco", 8],
  [/costa ric/i, "Costa-Riquenho", 8], [/mexican/i, "Mexicano", 6], [/egyptian/i, "Egípcio", 8], [/qatar/i, "Catariano", 8],
  [/indian super/i, "Indiano", 7], [/south african/i, "Sul-Africano", 7], [/friendly|amistoso/i, "Amistosos", 7],
];
const DET = { FT: "Encerrado", HT: "Intervalo", AET: "Encerrado (prorrogação)", "FT-Pens": "Encerrado (pênaltis)", Postponed: "Adiado", Canceled: "Cancelado", Abandoned: "Abandonado", Delayed: "Atrasado" };

const FASES = [[/round of 16/gi, "oitavas de final"], [/quarter-?finals?/gi, "quartas de final"], [/semi-?finals?/gi, "semifinal"],
  [/finals?\b/gi, "final"], [/1st leg/gi, "ida"], [/2nd leg/gi, "volta"], [/group ([a-z])\b/gi, "grupo $1"], [/second round/gi, "2ª fase"],
  [/third round/gi, "3ª fase"], [/first round/gi, "1ª fase"], [/round (\d+)/gi, "rodada $1"], [/western conference/gi, "Conferência Oeste"],
  [/eastern conference/gi, "Conferência Leste"], [/championship playoff/gi, "decisão"], [/qualifiers?/gi, "classificatória"], [/play-?offs?/gi, "playoffs"]];
function fase(t) { t = String(t || "").replace(/\d{4}-\d{2} [^-]+ - /, ""); for (const [re, n] of FASES) t = t.replace(re, n); return t.trim(); }

function liga(nota) {
  const [base, ...resto] = String(nota || "Outros").split(",");
  for (const [re, nome, prio] of NOMES) if (re.test(base) || re.test(nota)) return { nome: nome || base.trim(), prio, fase: fase(resto.join(",")) };
  return { nome: base.trim(), prio: 8, fase: fase(resto.join(",")) };
}

function hojeBRT(desloc = 0) {
  const d = new Date(Date.now() - 3 * 3600e3 + desloc * 864e5);
  return d.toISOString().slice(0, 10).replace(/-/g, "");
}

function time(c) {
  const t = c.team || {};
  return { nome: t.shortDisplayName || t.displayName, sigla: t.abbreviation, escudo: t.logo || "", gols: c.score ?? null, venceu: !!c.winner,
           vermelhos: (c.statistics || []).find(s => s.name === "redCards")?.displayValue || undefined };
}

export async function onRequest(ctx) {
  const cache = caches.default;
  const chave = new Request(new URL("/api/aovivo", ctx.request.url).toString());
  const salvo = await cache.match(chave);
  if (salvo) return salvo;
  const url = `https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard?dates=${hojeBRT()}&limit=1000`;
  let eventos = [];
  try {
    const r = await fetch(url, { cf: { cacheTtl: 15, cacheEverything: true } });
    eventos = (await r.json()).events || [];
  } catch (e) {
    return new Response(JSON.stringify({ erro: "ESPN indisponível" }), { status: 502, headers: { "content-type": "application/json; charset=utf-8" } });
  }
  const jogos = eventos.map(ev => {
    const c = ev.competitions?.[0] || {}, st = ev.status?.type || {}, l = liga(c.altGameNote || ev.season?.slug);
    const casa = (c.competitors || []).find(x => x.homeAway === "home") || {}, fora = (c.competitors || []).find(x => x.homeAway === "away") || {};
    const det = st.shortDetail || "";
    return { id: ev.id, data: ev.date, estado: st.state, liga: l.nome, fase: l.fase, prio: l.prio,
             relogio: st.state === "in" ? (det === "HT" ? "Intervalo" : (ev.status?.displayClock || det)) : "",
             detalhe: DET[det] || (st.state === "post" ? "Encerrado" : ""),
             casa: time(casa), fora: time(fora),
             link: `https://www.espn.com.br/futebol/partida/_/jogoId/${ev.id}` };
  });
  const corpo = JSON.stringify({ gerado_utc: new Date().toISOString().slice(0, 19) + "Z", fonte: "ESPN", jogos });
  const resp = new Response(corpo, { headers: { "content-type": "application/json; charset=utf-8", "cache-control": "public, max-age=20",
                                               "access-control-allow-origin": "*" } });
  ctx.waitUntil(cache.put(chave, resp.clone()));
  return resp;
}
