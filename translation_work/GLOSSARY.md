# Glossário e Guia de Localização PT-BR — Animal Crossing (GC / GAFE01)

## 1. Diretrizes Gerais
- **Tom:** Natural, brasileiro, acolhedor e bem-humorado — cada personagem mantém sua personalidade (Rover falante e simpático, Tom Nook vendedor esperto, moradores com manias próprias).
- **Piadas e gírias:** Adaptadas para o português brasileiro e cultura local (expressões naturais, trocadilhos recriados em vez de tradução literal).
- **Largura de linha:** Alvo de **até ~32 caracteres por linha** (evitando quebra automática feia ou overflow na caixa de diálogo do GameCube).
- **Tags e códigos de controle:** **NUNCA** remover, duplicar ou alterar a ordem dos códigos `{END}`, `{CONT}`, `{CLEAR}`, `{BTN}`, `{PLAYER}`, `{TOWN}`, `{ISLAND}`, `{CC:...}`, `{TAG:...}`.
- **Acentuação suportada nativamente pela fonte (1 byte cada):** `á, à, â, ã, é, ê, í, ó, ô, õ, ú, ü, ç, Á, À, Â, Ã, É, Ê, Í, Ó, Ô, Õ, Ú, Ü, Ç, ª, º`.
- **Orçamento de bytes:** Cada `.bin` precisa caber dentro do tamanho alocado no `RARC` original:
  - `message_data.bin`: máx. `2.700.000` bytes (cada diálogo individual <= `1.536` bytes)
  - `select_data.bin`: máx. `7.000` bytes
  - `string_data.bin`: máx. `20.000` bytes

## 2. Locais Originais (PRESERVADOS)
| Original | PT-BR (mantido) |
| :--- | :--- |
| Nook's Cranny | Nook's Cranny |
| Stop 'n Nook | Stop 'n Nook |
| Nookway | Nookway |
| Nookington's | Nookington's |
| Able Sisters | Able Sisters |
| Museum | Museum |
| Post Office | Post Office |
| Police Station | Police Station |
| Wishing Well | Wishing Well |
| Train Station | Train Station |

## 3. Personagens Especiais / NPCs (PRESERVADOS)
`Tom Nook`, `Rover`, `Porter`, `Blathers`, `K.K.`, `Redd`, `Katrina`, `Saharah`, `Wendell`, `Jingle`, `Gracie`, `Joan`, `Pelly`, `Phyllis`, `Pete`, `Copper`, `Booker`, `Jack`, `Gyroid`, `Chip`, `Timmy`, `Tommy`, `Resetti`, `Tortimer`, `Mabel`, `Sable`, `Kapp'n`.

## 4. Insetos (Localizados)
| EN | PT-BR |
| :--- | :--- |
| common butterfly | borboleta-comum |
| yellow butterfly | borboleta-amarela |
| tiger butterfly | borboleta-tigre |
| purple butterfly | borboleta-roxa |
| robust cicada | cigarra-robusta |
| walker cicada | cigarra-andante |
| evening cicada | cigarra-vespertina |
| brown cicada | cigarra-marrom |
| bee | abelha |
| common dragonfly | libélula-comum |
| red dragonfly | libélula-vermelha |
| darner dragonfly | libélula-agulha |
| banded dragonfly | libélula-listrada |
| long locust | gafanhoto-longo |
| migratory locust | gafanhoto-migratório |
| cricket | grilo |
| grasshopper | esperançinha |
| bell cricket | grilo-sino |
| pine cricket | grilo-pinheiro |
| drone beetle | besouro-verde |
| dynastid beetle | besouro-rinoceronte |
| flat stag beetle | besouro-chato |
| jewel beetle | besouro-joia |
| longhorn beetle | besouro-serra-pau |
| ladybug | joaninha |
| spotted ladybug | joaninha-pintada |
| mantis | louva-a-deus |
| firefly | vaga-lume |
| cockroach | barata |
| saw stag beetle | besouro-serra |
| mountain beetle | besouro-da-serra |
| giant beetle | besouro-gigante |

## 5. Peixes (Localizados)
| EN | PT-BR |
| :--- | :--- |
| crucian carp | carpa-cruciana |
| brook trout | truta-de-riacho |
| carp | carpa |
| koi | carpa-koi |
| catfish | bagre |
| small bass | robalo-pequeno |
| bass | robalo |
| large bass | robalo-grande |
| bluegill | perca-sol |
| giant catfish | bagre-gigante |
| giant snakehead | cabeça-de-cobra |
| barbel steed | barbo |
| dace | leucisco |
| pale chub | piaba-pálida |
| bitterling | amarguinho |
| loach | cobitídeo |
| pond smelt | eperlano |
| sweetfish | ayu |
| cherry salmon | salmão-cereja |
| large char | truta-gigante |
| rainbow trout | truta-arco-íris |
| stringfish | salmão-do-danúbio |
| salmon | salmão |
| goldfish | peixinho-dourado |
| popeyed goldfish | peixe-telescópio |
| guppy | lebiste |
| angelfish | acará-bandeira |
| piranha | piranha |
| arowana | aruanã |
| eel | enguia |
| freshwater goby | gobião |
| pond skater | percevejo-d'água |
| crawfish | lagostim |
| frog | sapo |
| killifish | killi |
| jellyfish | água-viva |
| sea bass | robalo-marinho |
| red snapper | pargo-vermelho |
| barred knifejaw | sargo-listrado |
| coelacanth | celacanto |
| arapaima | pirarucu |

*(Lista ampliada/revisada conforme os IDs exatos encontrados em `string_data.json`.)*
