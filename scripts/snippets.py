"""Preview snippets for the site, hand-tagged with highlight roles.

Markup: «role|text» colors `text` with the role's group (see ROLE in
build_site.py); untagged text uses Normal. A line starting with «cur|» is the
cursor line. `search` is the word shown as a search match.
"""

SNIPPETS = {
    'rust': {'label': 'Rust', 'file': 'palette.rs', 'search': 'DEFAULT', 'text': r'''«c|// Look up a color, falling back to the theme default.»
«k|use» «mod|std»«o|::»«mod|collections»«o|::»«t|HashMap»«d|;»

«k|const» «cn|DEFAULT»«d|:» «t|u32» «o|=» «n|0x1E222A»«d|;»

«a|#[derive(Debug, Clone)]»
«k|pub» «k|struct» «t|Palette» «d|{»
    «p|name»«d|:» «t|String»«d|,»
    «p|colors»«d|:» «t|HashMap»«d|<»«o|&»«sp|'static» «t|str»«d|,» «t|u32»«d|>,»
«d|}»

«k|impl» «t|Palette» «d|{»
    «k|pub» «k|fn» «f|get»«d|(»«o|&»«sb|self»«d|,» «pa|key»«d|:» «o|&»«t|str»«d|)» «o|->» «t|u32» «d|{»
«cur|»        «k|match» «sb|self»«d|.»«p|colors»«d|.»«f|get»«d|(»«pa|key»«d|)» «d|{»
            «t|Some»«d|(»«o|&»c«d|)» «o|=>» c«d|,»
            «t|None» «o|=>» «d|{»
                «m|println!»«d|(»«s|"{}: no »«sp|{key}»«s|"»«d|,» «sb|self»«d|.»«p|name»«d|);»
                «cn|DEFAULT»
            «d|}»
        «d|}»
    «d|}»
«d|}»'''},

    'python': {'label': 'Python', 'file': 'palette.py', 'search': 'DEFAULT', 'text': r'''«c|# Look up a color, falling back to the theme default.»
«k|from» «mod|dataclasses» «k|import» «f|dataclass»«d|,» «f|field»
«k|from» «mod|typing» «k|import» «t|Final»

«cn|DEFAULT»«d|:» «t|Final» «o|=» «n|0x1E222A»


«a|@dataclass»
«k|class» «t|Palette»«d|:»
    «s|"""A named set of colors."""»

    «p|name»«d|:» «t|str»
    «p|colors»«d|:» «t|dict»«d|[»«t|str»«d|,» «t|int»«d|]» «o|=» «f|field»«d|(»«pa|default_factory»«o|=»«t|dict»«d|)»

    «k|def» «f|get»«d|(»«sb|self»«d|,» «pa|key»«d|:» «t|str»«d|)» «o|->» «t|int»«d|:»
«cur|»        «k|if» «pa|key» «k|in» «sb|self»«d|.»«p|colors»«d|:»
            «k|return» «sb|self»«d|.»«p|colors»«d|[»«pa|key»«d|]»
        «f|print»«d|(»«s|f"»«sp|{self.name}»«s|: no »«sp|{key}»«s|"»«d|)»
        «k|return» «cn|DEFAULT»'''},

    'go': {'label': 'Go', 'file': 'palette.go', 'search': 'Default', 'text': r'''«c|// Get looks up a color, falling back to the theme default.»
«k|package» «mod|palette»

«k|import» «s|"fmt"»

«k|const» «cn|Default» «t|uint32» «o|=» «n|0x1E222A»

«k|type» «t|Palette» «k|struct» «d|{»
    «p|Name»   «t|string»
    «p|Colors» «k|map»«d|[»«t|string»«d|]»«t|uint32»
«d|}»

«k|func» «d|(»«pa|p» «o|*»«t|Palette»«d|)» «f|Get»«d|(»«pa|key» «t|string»«d|)» «t|uint32» «d|{»
«cur|»    «k|if» c«d|,» ok «o|:=» «pa|p»«d|.»«p|Colors»«d|[»«pa|key»«d|];» ok «d|{»
        «k|return» c
    «d|}»
    «mod|fmt»«d|.»«f|Printf»«d|(»«s|"»«sp|%s»«s|: no »«sp|%s\n»«s|"»«d|,» «pa|p»«d|.»«p|Name»«d|,» «pa|key»«d|)»
    «k|return» «cn|Default»
«d|}»'''},

    'javascript': {'label': 'JavaScript', 'file': 'palette.js', 'search': 'DEFAULT', 'text': r'''«c|// Look up a color, falling back to the theme default.»
«k|import» «d|{» «f|readFile» «d|}» «k|from» «s|'node:fs/promises'»«d|;»

«k|const» «cn|DEFAULT» «o|=» «n|0x1e222a»«d|;»

«k|export» «k|class» «t|Palette» «d|{»
  «k|constructor»«d|(»«pa|name»«d|,» «pa|colors» «o|=» «k|new» «t|Map»«d|())» «d|{»
    «sb|this»«d|.»«p|name» «o|=» «pa|name»«d|;»
    «sb|this»«d|.»«p|colors» «o|=» «pa|colors»«d|;»
  «d|}»

  «k|static» «k|async» «f|load»«d|(»«pa|path»«d|)» «d|{»
    «k|const» «d|{» «p|name»«d|,» «p|colors» «d|}» «o|=» «t|JSON»«d|.»«f|parse»«d|(»«k|await» «f|readFile»«d|(»«pa|path»«d|,» «s|'utf8'»«d|));»
    «k|return» «k|new» «t|Palette»«d|(»«p|name»«d|,» «k|new» «t|Map»«d|(»«t|Object»«d|.»«f|entries»«d|(»«p|colors»«d|)));»
  «d|}»

  «f|get»«d|(»«pa|key»«d|)» «d|{»
«cur|»    «k|if» «d|(»«sb|this»«d|.»«p|colors»«d|.»«f|has»«d|(»«pa|key»«d|))» «k|return» «sb|this»«d|.»«p|colors»«d|.»«f|get»«d|(»«pa|key»«d|);»
    «sb|console»«d|.»«f|warn»«d|(»«s|`»«sp|${this.name}»«s|: no »«sp|${key}»«s|`»«d|);»
    «k|return» «cn|DEFAULT»«d|;»
  «d|}»
«d|}»'''},

    'typescript': {'label': 'TypeScript', 'file': 'palette.ts', 'search': 'DEFAULT', 'text': r'''«c|// Look up a color, falling back to the theme default.»
«k|type» «t|Rgb» «o|=» «t|number»«d|;»

«k|const» «cn|DEFAULT»«d|:» «t|Rgb» «o|=» «n|0x1e222a»«d|;»

«k|export» «k|interface» «t|Named» «d|{»
  «k|readonly» «p|name»«d|:» «t|string»«d|;»
«d|}»

«k|export» «k|class» «t|Palette» «k|implements» «t|Named» «d|{»
  «k|constructor»«d|(»
    «k|readonly» «pa|name»«d|:» «t|string»«d|,»
    «k|private» «pa|colors»«d|:» «t|Map»«d|<»«t|string»«d|,» «t|Rgb»«d|>» «o|=» «k|new» «t|Map»«d|(),»
  «d|)» «d|{}»

  «f|get»«d|(»«pa|key»«d|:» «t|string»«d|):» «t|Rgb» «d|{»
«cur|»    «k|return» «sb|this»«d|.»«p|colors»«d|.»«f|get»«d|(»«pa|key»«d|)» «o|??» «f|fallback»«d|(»«sb|this»«d|.»«p|name»«d|,» «pa|key»«d|);»
  «d|}»
«d|}»

«k|function» «f|fallback»«d|(»«pa|name»«d|:» «t|string»«d|,» «pa|key»«d|:» «t|string»«d|):» «t|Rgb» «d|{»
  «sb|console»«d|.»«f|warn»«d|(»«s|`»«sp|${name}»«s|: no »«sp|${key}»«s|`»«d|);»
  «k|return» «cn|DEFAULT»«d|;»
«d|}»'''},

    'java': {'label': 'Java', 'file': 'Palette.java', 'search': 'DEFAULT', 'text': r'''«c|// Look up a color, falling back to the theme default.»
«k|package» «mod|dev»«d|.»«mod|darkfiber»«d|;»

«k|import» «mod|java»«d|.»«mod|util»«d|.»«t|Map»«d|;»

«k|public» «k|record» «t|Palette»«d|(»«t|String» «p|name»«d|,» «t|Map»«d|<»«t|String»«d|,» «t|Integer»«d|>» «p|colors»«d|)» «d|{»
    «k|static» «k|final» «t|int» «cn|DEFAULT» «o|=» «n|0x1E222A»«d|;»

    «a|@Override»
    «k|public» «t|String» «f|toString»«d|()» «d|{»
        «k|return» «s|"Palette["» «o|+» «p|name» «o|+» «s|"]"»«d|;»
    «d|}»

    «k|public» «t|int» «f|get»«d|(»«t|String» «pa|key»«d|)» «d|{»
«cur|»        «t|Integer» c «o|=» «p|colors»«d|.»«f|get»«d|(»«pa|key»«d|);»
        «k|if» «d|(»c «o|!=» «cn|null»«d|)» «k|return» c«d|;»
        «t|System»«d|.»«p|err»«d|.»«f|printf»«d|(»«s|"»«sp|%s»«s|: no »«sp|%s%n»«s|"»«d|,» «p|name»«d|,» «pa|key»«d|);»
        «k|return» «cn|DEFAULT»«d|;»
    «d|}»
«d|}»'''},

    'kotlin': {'label': 'Kotlin', 'file': 'Palette.kt', 'search': 'DEFAULT', 'text': r'''«c|// Look up a color, falling back to the theme default.»
«k|package» «mod|dev»«d|.»«mod|darkfiber»

«k|const» «k|val» «cn|DEFAULT»«d|:» «t|Int» «o|=» «n|0x1E222A»

«k|data» «k|class» «t|Palette»«d|(»
    «k|val» «p|name»«d|:» «t|String»«d|,»
    «k|val» «p|colors»«d|:» «t|Map»«d|<»«t|String»«d|,» «t|Int»«d|>» «o|=» «f|emptyMap»«d|(),»
«d|)» «d|{»
    «k|operator» «k|fun» «f|get»«d|(»«pa|key»«d|:» «t|String»«d|):» «t|Int» «o|=»
«cur|»        «p|colors»«d|[»«pa|key»«d|]» «o|?:» «f|run» «d|{»
            «f|println»«d|(»«s|"»«sp|$name»«s|: no »«sp|$key»«s|"»«d|)»
            «cn|DEFAULT»
        «d|}»

    «k|companion» «k|object» «d|{»
        «k|fun» «f|of»«d|(»«pa|name»«d|:» «t|String»«d|,» «k|vararg» «pa|pairs»«d|:» «t|Pair»«d|<»«t|String»«d|,» «t|Int»«d|>)» «o|=»
            «t|Palette»«d|(»«pa|name»«d|,» «f|mapOf»«d|(»«o|*»«pa|pairs»«d|))»
    «d|}»
«d|}»'''},
}
