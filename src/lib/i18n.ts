/** Localization data and hreflang helpers for the es/pt/it editions. */

export const SITE_URL = "https://www.boundlessblack2.guide";

export const LOCALES = ["en", "es", "pt", "it"] as const;
export type Locale = (typeof LOCALES)[number];
export type TranslatedLocale = Exclude<Locale, "en">;

export const TRANSLATED_LOCALES: TranslatedLocale[] = ["es", "pt", "it"];

export const LOCALE_LABEL: Record<Locale, string> = {
  en: "English",
  es: "Español",
  pt: "Português",
  it: "Italiano",
};

export const LOCALE_HTML_LANG: Record<Locale, string> = {
  en: "en",
  es: "es",
  pt: "pt-BR",
  it: "it",
};

export const LOCALE_OG_LOCALE: Record<Locale, string> = {
  en: "en_US",
  es: "es_ES",
  pt: "pt_BR",
  it: "it_IT",
};

export type LocalizedPage = "home" | "install" | "patch" | "pokedex";

export function pagePath(locale: Locale, page: LocalizedPage): string {
  const suffix =
    page === "home" ? "/" : page === "install" ? "/install/" : page === "patch" ? "/patch/" : "/pokedex/";
  if (locale === "en") return suffix;
  if (page === "home") return `/${locale}/`;
  return `/${locale}${suffix}`;
}

/** Absolute hreflang set for a localized page cluster (en + es + pt + it + x-default). */
export function alternatesFor(page: LocalizedPage): { hreflang: string; href: string }[] {
  const list = LOCALES.map((locale) => ({
    hreflang: LOCALE_HTML_LANG[locale],
    href: SITE_URL + pagePath(locale, page),
  }));
  list.push({ hreflang: "x-default", href: SITE_URL + pagePath("en", page) });
  return list;
}

export interface LocaleCopy {
  home: {
    title: string;
    description: string;
    h1: string;
    tagline: string;
    intro: string;
    factsTitle: string;
    facts: { label: string; value: string }[];
    exploreTitle: string;
    links: { label: string; href: string; desc: string }[];
    englishNote: string;
  };
  install: {
    title: string;
    description: string;
    h1: string;
    intro: string;
    steps: { n: string; title: string; body: string }[];
    englishNote: string;
  };
  patch: {
    title: string;
    description: string;
    h1: string;
    intro: string;
    colVersion: string;
    colDate: string;
    colSave: string;
    colSource: string;
    saveNotStated: string;
    saveInitial: string;
    footerNote: string;
    englishNote: string;
  };
  pokedex: {
    title: string;
    description: string;
    h1: string;
    intro: string;
    gensTitle: string;
    englishNote: string;
  };
  nav: { home: string; install: string; patch: string; pokedex: string; docs: string };
}

export const COPY: Record<TranslatedLocale, LocaleCopy> = {
  es: {
    nav: { home: "Inicio", install: "Instalación", patch: "Parches", pokedex: "Pokédex", docs: "Documentación" },
    home: {
      title: "Guía Pokémon Boundless Black 2 — Pokédex, rutas e instalación",
      description:
        "Guía no oficial de Boundless Black 2: instalación paso a paso, notas de parche, Pokédex de 1.098 entradas, 161 rutas, límites de nivel, Mega Piedras y encuentros especiales.",
      h1: "Guía Pokémon Boundless Black 2",
      tagline: "Guía completa en español del hack ROM Boundless Black 2",
      intro:
        "Boundless Black 2 es un hack ROM de Pokémon Negro 2 que amplía el juego original en lugar de recortarlo: Pokédex nacional completa de 1.025 especies, tipo Hada y movimientos modernos, Mega Evolución, una segunda región (Johto) tras el Hall de la Fama y límites de nivel en vez de escalado. Esta guía convierte el documento oficial del proyecto en páginas que puedes consultar.",
      factsTitle: "Ficha rápida",
      facts: [
        { label: "Desarrollador", value: "magickappy (proyecto fan no oficial)" },
        { label: "Juego base", value: "Pokémon Negro 2 / Blanco 2 (Nintendo DS)" },
        { label: "Versión actual", value: "v1.0.8" },
        { label: "Alcance", value: "Unova + Johto · 1.025 especies · 161 zonas" },
        { label: "Plataformas", value: "melonDS, DraStic, flashcard o 3DS modificada" },
      ],
      exploreTitle: "Empieza por aquí",
      links: [
        { label: "Instalación", href: "/es/install/", desc: "De una ROM limpia a tu primera batalla en cuatro pasos." },
        { label: "Pokédex", href: "/es/pokedex/", desc: "1.025 especies y 1.098 entradas, con formas separadas." },
        { label: "Notas de parche", href: "/es/patch/", desc: "Qué cambia en cada versión oficial y si necesitas partida nueva." },
        { label: "Rutas", href: "/routes/", desc: "Las 161 zonas con tablas de encuentros (en inglés)." },
        { label: "Límites de nivel", href: "/level-caps/", desc: "De 15 a 74, gimnasio a gimnasio (en inglés)." },
        { label: "Mega Evolución", href: "/mega-evolution/", desc: "Las 124 Mega Piedras y dónde encontrarlas (en inglés)." },
      ],
      englishNote:
        "Las tablas de datos detalladas (encuentros, trainers, Mega Piedras) están en inglés. Esta edición en español cubre la instalación, las versiones y el resumen del Pokédex.",
    },
    install: {
      title: "Cómo instalar Boundless Black 2 — Guía paso a paso",
      description:
        "Instala Boundless Black 2 en cuatro pasos: consigue tu propia ROM de Negro 2, aplica el parcheador oficial en el navegador, configura melonDS y elige tu inicial.",
      h1: "Cómo instalar Boundless Black 2",
      intro:
        "Boundless Black 2 se distribuye como parche, no como juego completo. Necesitas tu propia ROM de Pokémon Negro 2 o Blanco 2 obtenida legalmente y aplicarle el parche tú mismo. Esta guía no aloja ROMs, parches ni partidas guardadas.",
      steps: [
        {
          n: "01",
          title: "Prepara tu propia ROM de Negro 2",
          body: "Consigue un volcado legal de Pokémon Negro 2 o Blanco 2 en formato .nds, limpio y sin otros parches, traducciones ni partidas guardadas. El parcheador espera los bytes originales; si la ROM ya está modificada, el resultado puede quedar corrupto.",
        },
        {
          n: "02",
          title: "Aplica el parcheador oficial en el navegador",
          body: "El proyecto incluye un parcheador que se ejecuta por completo en tu navegador: nada se sube a un servidor. Abre el parcheador desde la documentación oficial, selecciona tu ROM limpia, elige la dificultad y genera un .nds nuevo. Conserva la ROM original intacta para volver a parchear cuando salga una versión nueva.",
        },
        {
          n: "03",
          title: "Configura melonDS o hardware real",
          body: "En PC, melonDS es el emulador más compatible. En Android, usa melonDS para Android o DraStic con la opción de alta compatibilidad. En hardware original, ejecuta el archivo desde una flashcard o instálalo como CIA en una 3DS modificada. Las partidas son .sav: haz una copia antes de cada actualización.",
        },
        {
          n: "04",
          title: "Elige tu inicial y empieza",
          body: "Tras la introducción eliges entre Snivy, Tepig y Oshawott: los mismos iniciales de Unova, con movimientos y evoluciones actualizados. El límite de nivel empieza en 15 y solo sube al vencer cada gimnasio, así que planifica el equipo según el límite vigente.",
        },
      ],
      englishNote: "La guía de instalación completa, con solución de errores, está en inglés:",
    },
    patch: {
      title: "Notas de parche de Boundless Black 2 — Historial de versiones",
      description:
        "Historial oficial de versiones de Boundless Black 2: qué confirma cada commit y si necesitas empezar una partida nueva. Compatibilidad de guardado no indicada oficialmente.",
      h1: "Notas de parche",
      intro:
        "El repositorio oficial no publica GitHub Releases ni etiquetas. Las entradas siguientes transcriben únicamente lo que confirman los commits oficiales y la página de descarga oficial.",
      colVersion: "Versión",
      colDate: "Fecha",
      colSave: "¿Partida nueva?",
      colSource: "Fuente oficial",
      saveNotStated: "No indicado oficialmente",
      saveInitial: "Primera versión, sin actualización previa",
      footerNote:
        "«No indicado oficialmente» significa exactamente eso: la fuente no dice si una partida antigua sigue siendo compatible ni si hace falta una nueva. No es una garantía de compatibilidad. Haz una copia de tu .sav y prueba antes de reemplazar tu versión actual.",
      englishNote: "El desglose detallado de cada versión está en inglés:",
    },
    pokedex: {
      title: "Pokédex de Boundless Black 2 — 1.025 especies",
      description:
        "Pokédex de Boundless Black 2: 1.025 especies del Pokédex Nacional en 1.098 entradas, incluidas 73 formas y variantes con página propia.",
      h1: "Pokédex",
      intro:
        "1.025 especies del Pokédex Nacional repartidas en 1.098 entradas. Las 73 formas y variantes adicionales tienen página propia con sus tipos y estadísticas. 887 entradas aparecen en la documentación oficial como encuentros salvajes o Pokémon de entrenadores.",
      gensTitle: "Por generación",
      englishNote:
        "El buscador interactivo con filtros por tipo, generación y método de encuentro está en inglés:",
    },
  },
  pt: {
    nav: { home: "Início", install: "Instalação", patch: "Patches", pokedex: "Pokédex", docs: "Documentação" },
    home: {
      title: "Guia Pokémon Boundless Black 2 — Pokédex, rotas e instalação",
      description:
        "Guia não oficial de Boundless Black 2: instalação passo a passo, notas de patch, Pokédex com 1.098 entradas, 161 rotas, limites de nível, Mega Pedras e encontros especiais.",
      h1: "Guia Pokémon Boundless Black 2",
      tagline: "Guia completo em português do hack ROM Boundless Black 2",
      intro:
        "Boundless Black 2 é um hack ROM de Pokémon Black 2 que expande o jogo original em vez de encurtá-lo: Pokédex nacional completa com 1.025 espécies, tipo Fada e moves modernos, Mega Evolução, uma segunda região (Johto) após o Hall da Fama e limites de nível em vez de escala automática. Este guia transforma o documento oficial do projeto em páginas fáceis de consultar.",
      factsTitle: "Ficha rápida",
      facts: [
        { label: "Desenvolvedor", value: "magickappy (projeto de fã não oficial)" },
        { label: "Jogo base", value: "Pokémon Black 2 / White 2 (Nintendo DS)" },
        { label: "Versão atual", value: "v1.0.8" },
        { label: "Escopo", value: "Unova + Johto · 1.025 espécies · 161 áreas" },
        { label: "Plataformas", value: "melonDS, DraStic, flashcard ou 3DS modificado" },
      ],
      exploreTitle: "Comece por aqui",
      links: [
        { label: "Instalação", href: "/pt/install/", desc: "De uma ROM limpa à primeira batalha em quatro passos." },
        { label: "Pokédex", href: "/pt/pokedex/", desc: "1.025 espécies e 1.098 entradas, com formas separadas." },
        { label: "Notas de patch", href: "/pt/patch/", desc: "O que muda em cada versão oficial e se precisa de novo save." },
        { label: "Rotas", href: "/routes/", desc: "As 161 áreas com tabelas de encontros (em inglês)." },
        { label: "Limites de nível", href: "/level-caps/", desc: "De 15 a 74, ginásio por ginásio (em inglês)." },
        { label: "Mega Evolução", href: "/mega-evolution/", desc: "As 124 Mega Pedras e onde encontrá-las (em inglês)." },
      ],
      englishNote:
        "As tabelas detalhadas (encontros, treinadores, Mega Pedras) estão em inglês. Esta edição em português cobre instalação, versões e o resumo da Pokédex.",
    },
    install: {
      title: "Como instalar Boundless Black 2 — Guia passo a passo",
      description:
        "Instale Boundless Black 2 em quatro passos: obtenha sua própria ROM de Black 2, aplique o patcher oficial no navegador, configure o melonDS e escolha seu inicial.",
      h1: "Como instalar Boundless Black 2",
      intro:
        "Boundless Black 2 é distribuído como patch, não como jogo completo. Você precisa da sua própria ROM de Pokémon Black 2 ou White 2 obtida legalmente e deve aplicar o patch por conta própria. Este guia não hospeda ROMs, patches nem saves.",
      steps: [
        {
          n: "01",
          title: "Prepare sua própria ROM de Black 2",
          body: "Use um dump legal de Pokémon Black 2 ou White 2 em .nds, limpo, sem outros patches, traduções ou saves embutidos. O patcher espera os bytes originais; se a ROM já estiver modificada, o arquivo final pode sair corrompido.",
        },
        {
          n: "02",
          title: "Aplique o patcher oficial no navegador",
          body: "O projeto inclui um patcher que roda inteiramente no navegador: nada é enviado a um servidor. Abra o patcher pela documentação oficial, selecione sua ROM limpa, escolha a dificuldade e gere um novo .nds. Mantenha a ROM original intacta para repatchar quando sair uma versão nova.",
        },
        {
          n: "03",
          title: "Configure o melonDS ou hardware real",
          body: "No PC, o melonDS é o emulador mais compatível. No Android, use o melonDS para Android ou o DraStic com a opção de alta compatibilidade. Em hardware original, rode o arquivo por flashcard ou instale como CIA em um 3DS modificado. Os saves são .sav: faça backup antes de cada atualização.",
        },
        {
          n: "04",
          title: "Escolha seu inicial e comece",
          body: "Depois da introdução você escolhe entre Snivy, Tepig e Oshawott: os mesmos iniciais de Unova, com movesets e evoluções atualizados. O limite de nível começa em 15 e só sobe ao vencer cada ginásio, então planeje o time conforme o limite atual.",
        },
      ],
      englishNote: "O guia de instalação completo, com solução de erros, está em inglês:",
    },
    patch: {
      title: "Notas de patch de Boundless Black 2 — Histórico de versões",
      description:
        "Histórico oficial de versões de Boundless Black 2: o que cada commit confirma e se você precisa começar um novo save. Compatibilidade de save não indicada oficialmente.",
      h1: "Notas de patch",
      intro:
        "O repositório oficial não publica GitHub Releases nem tags. As entradas abaixo transcrevem apenas o que os commits oficiais e a página de download oficial confirmam.",
      colVersion: "Versão",
      colDate: "Data",
      colSave: "Novo save?",
      colSource: "Fonte oficial",
      saveNotStated: "Não indicado oficialmente",
      saveInitial: "Primeira versão, sem atualização anterior",
      footerNote:
        "«Não indicado oficialmente» significa exatamente isso: a fonte não diz se um save antigo continua compatível nem se é preciso um novo. Não é uma garantia de compatibilidade. Faça backup do seu .sav e teste antes de substituir a versão atual.",
      englishNote: "O detalhamento de cada versão está em inglês:",
    },
    pokedex: {
      title: "Pokédex de Boundless Black 2 — 1.025 espécies",
      description:
        "Pokédex de Boundless Black 2: 1.025 espécies da Pokédex Nacional em 1.098 entradas, incluindo 73 formas e variantes com página própria.",
      h1: "Pokédex",
      intro:
        "1.025 espécies da Pokédex Nacional distribuídas em 1.098 entradas. As 73 formas e variantes adicionais têm página própria com tipos e estatísticas. 887 entradas aparecem na documentação oficial como encontros selvagens ou Pokémon de treinadores.",
      gensTitle: "Por geração",
      englishNote:
        "A busca interativa com filtros por tipo, geração e método de encontro está em inglês:",
    },
  },
  it: {
    nav: { home: "Home", install: "Installazione", patch: "Patch", pokedex: "Pokédex", docs: "Documentazione" },
    home: {
      title: "Guida Pokémon Boundless Black 2 — Pokédex, percorsi e installazione",
      description:
        "Guida non ufficiale a Boundless Black 2: installazione passo passo, note di patch, Pokédex con 1.098 voci, 161 percorsi, limiti di livello, Mega Pietre e incontri speciali.",
      h1: "Guida Pokémon Boundless Black 2",
      tagline: "Guida completa in italiano alla ROM hack Boundless Black 2",
      intro:
        "Boundless Black 2 è una ROM hack di Pokémon Nero 2 che espande il gioco originale invece di accorciarlo: Pokédex nazionale completo con 1.025 specie, tipo Folletto e mosse moderne, Mega Evoluzione, una seconda regione (Johto) dopo la Sala d'Onore e limiti di livello al posto del livellamento automatico. Questa guida trasforma il documento ufficiale del progetto in pagine consultabili.",
      factsTitle: "Scheda rapida",
      facts: [
        { label: "Sviluppatore", value: "magickappy (progetto amatoriale non ufficiale)" },
        { label: "Gioco base", value: "Pokémon Nero 2 / Bianco 2 (Nintendo DS)" },
        { label: "Versione attuale", value: "v1.0.8" },
        { label: "Ambito", value: "Unova + Johto · 1.025 specie · 161 aree" },
        { label: "Piattaforme", value: "melonDS, DraStic, flashcard o 3DS modificato" },
      ],
      exploreTitle: "Inizia da qui",
      links: [
        { label: "Installazione", href: "/it/install/", desc: "Da una ROM pulita alla prima lotta in quattro passi." },
        { label: "Pokédex", href: "/it/pokedex/", desc: "1.025 specie e 1.098 voci, con le forme separate." },
        { label: "Note di patch", href: "/it/patch/", desc: "Cosa cambia in ogni versione ufficiale e se serve un nuovo salvataggio." },
        { label: "Percorsi", href: "/routes/", desc: "Le 161 aree con tabelle degli incontri (in inglese)." },
        { label: "Limiti di livello", href: "/level-caps/", desc: "Da 15 a 74, palestra per palestra (in inglese)." },
        { label: "Mega Evoluzione", href: "/mega-evolution/", desc: "Le 124 Mega Pietre e dove trovarle (in inglese)." },
      ],
      englishNote:
        "Le tabelle dettagliate (incontri, allenatori, Mega Pietre) sono in inglese. Questa edizione italiana copre installazione, versioni e riepilogo del Pokédex.",
    },
    install: {
      title: "Come installare Boundless Black 2 — Guida passo passo",
      description:
        "Installa Boundless Black 2 in quattro passi: procurati la tua ROM di Nero 2, applica il patcher ufficiale nel browser, configura melonDS e scegli lo starter.",
      h1: "Come installare Boundless Black 2",
      intro:
        "Boundless Black 2 è distribuito come patch, non come gioco completo. Serve una tua ROM di Pokémon Nero 2 o Bianco 2 ottenuta legalmente, a cui applicherai la patch da solo. Questo sito non ospita ROM, patch o salvataggi.",
      steps: [
        {
          n: "01",
          title: "Prepara la tua ROM di Nero 2",
          body: "Usa un dump legale di Pokémon Nero 2 o Bianco 2 in .nds, pulito e senza altre patch, traduzioni o salvataggi incorporati. Il patcher si aspetta i byte originali; se la ROM è già modificata, il file finale può risultare corrotto.",
        },
        {
          n: "02",
          title: "Applica il patcher ufficiale nel browser",
          body: "Il progetto include un patcher che gira interamente nel browser: nulla viene caricato su un server. Apri il patcher dalla documentazione ufficiale, seleziona la ROM pulita, scegli la difficoltà e genera un nuovo .nds. Conserva la ROM originale per ripatchare quando esce una nuova versione.",
        },
        {
          n: "03",
          title: "Configura melonDS o hardware reale",
          body: "Su PC melonDS è l'emulatore più compatibile. Su Android usa melonDS per Android o DraStic con l'opzione di alta compatibilità. Su hardware originale avvia il file da una flashcard o installalo come CIA su un 3DS modificato. I salvataggi sono .sav: fai un backup prima di ogni aggiornamento.",
        },
        {
          n: "04",
          title: "Scegli lo starter e inizia",
          body: "Dopo l'introduzione scegli tra Snivy, Tepig e Oshawott: gli stessi starter di Unova, con mosse ed evoluzioni aggiornate. Il limite di livello parte da 15 e sale solo dopo ogni palestra, quindi pianifica la squadra in base al limite attuale.",
        },
      ],
      englishNote: "La guida all'installazione completa, con soluzione degli errori, è in inglese:",
    },
    patch: {
      title: "Note di patch di Boundless Black 2 — Cronologia versioni",
      description:
        "Cronologia ufficiale delle versioni di Boundless Black 2: cosa conferma ogni commit e se serve un nuovo salvataggio. Compatibilità dei salvataggi non dichiarata ufficialmente.",
      h1: "Note di patch",
      intro:
        "Il repository ufficiale non pubblica GitHub Releases né tag. Le voci seguenti trascrivono solo ciò che confermano i commit ufficiali e la pagina di download ufficiale.",
      colVersion: "Versione",
      colDate: "Data",
      colSave: "Nuova partita?",
      colSource: "Fonte ufficiale",
      saveNotStated: "Non indicato ufficialmente",
      saveInitial: "Prima versione, nessun aggiornamento precedente",
      footerNote:
        "«Non indicato ufficialmente» significa esattamente questo: la fonte non dice se un vecchio salvataggio resta compatibile né se ne serve uno nuovo. Non è una garanzia di compatibilità. Fai un backup del tuo .sav e prova prima di sostituire la versione attuale.",
      englishNote: "Il dettaglio di ogni versione è in inglese:",
    },
    pokedex: {
      title: "Pokédex di Boundless Black 2 — 1.025 specie",
      description:
        "Pokédex di Boundless Black 2: 1.025 specie del Pokédex Nazionale in 1.098 voci, incluse 73 forme e varianti con pagina dedicata.",
      h1: "Pokédex",
      intro:
        "1.025 specie del Pokédex Nazionale distribuite in 1.098 voci. Le 73 forme e varianti aggiuntive hanno una pagina dedicata con tipi e statistiche. 887 voci compaiono nella documentazione ufficiale come incontri selvatici o Pokémon degli allenatori.",
      gensTitle: "Per generazione",
      englishNote:
        "La ricerca interattiva con filtri per tipo, generazione e metodo di incontro è in inglese:",
    },
  },
};
