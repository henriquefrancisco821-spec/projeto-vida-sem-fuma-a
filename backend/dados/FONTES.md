# De onde vêm os dados de `unidades_saude.csv`

Arquivo usado pelo `dados_iniciais.py` para preencher a tabela `unidade_saude` (RF09).
Separado por ponto e vírgula (`;`), em UTF-8. Só tem dados **públicos de serviços de saúde**:
nenhum dado de pessoa.

| Coluna | O que é |
| --- | --- |
| `nome` | Nome oficial da unidade |
| `tipo` | `UBS` ou `CAPS AD` (os únicos valores aceitos pelo banco) |
| `endereco` | Rua, número - bairro, CEP |
| `telefone` | Primeiro telefone oficial, no formato `(11) 0000-0000`. Vazio = ainda não conferido |
| `latitude`, `longitude` | Posição em graus (WGS 84, o mesmo padrão do GPS do celular) |
| `coordenada` | Se a posição é `exata`, `aproximada` ou se é preciso `conferir` (só documentação: não vai para o banco) |

## UBS (479)

- **Nome, endereço, CEP e posição:** camada oficial *Equipamento de Saúde – UBS / Posto de Saúde /
  Centro de Saúde* do [GeoSampa](https://geosampa.prefeitura.sp.gov.br) (Prefeitura de São
  Paulo). Arquivo `geoportal_equipamento_saude_ubs_posto_centro_v2.gpkg`, obtido pela cópia
  pública do repositório
  [lizoo92/gs-RadarUBS-SP](https://github.com/lizoo92/gs-RadarUBS-SP). Ficaram só as unidades
  do tipo "Unidade Básica de Saúde" das esferas municipal e estadual.
- As coordenadas da camada estão em SIRGAS 2000 / UTM 23S (EPSG:31983) e foram convertidas para
  latitude e longitude (EPSG:4326) com a biblioteca `pyproj`.
- **Telefone e endereço atualizados:** a camada do GeoSampa tem telefones antigos (a Prefeitura
  migrou muitos números para a faixa 5237-xxxx em 2026), então eles **não** foram usados. Os
  telefones atuais vieram da página
  [Coordenadorias Regionais de Saúde Sul](https://prefeitura.sp.gov.br/web/saude/w/coordenadorias-regionais-de-sa%C3%BAde-sul),
  consultada em 29/11/2026: 80 UBS das supervisões Santo Amaro/Cidade Ademar, Campo Limpo e
  Capela do Socorro. Para essas 80, o **endereço** também é o da página (mais novo que a camada).
  As demais UBS estão com telefone vazio e com o endereço do GeoSampa.
- Em 5 dessas 80 o endereço da página é diferente do da camada (Jardim Lídia, Mata Virgem, Parque
  dos Búfalos, Shangrilá/Ellus e Vila Arriete). A posição continua a do GeoSampa e está marcada
  como `conferir`: a unidade pode ter mudado de lugar.

## CAPS AD (35)

- **Nome, endereço, CEP e telefone:** página
  [Serviços dos Centros de Atenção Psicossocial (CAPS) por território](https://prefeitura.sp.gov.br/web/saude/w/servi%C3%A7os-dos-centros-de-aten%C3%A7%C3%A3o-psicossocial-caps-por-territ%C3%B3rio)
  da Secretaria Municipal da Saúde, consultada em 29/11/2026 (todos os CAPS AD II, III e IV).
- **Posição aproximada:** a página não traz coordenadas. A posição de cada CAPS AD é a **média
  das UBS oficiais com o mesmo começo de CEP**, conferida com o mapa de distritos do GeoSampa. Em
  4 unidades o ponto caiu no distrito vizinho e foi trocado pela média das UBS do distrito
  certo (Butantã, Redenção, Santana e Leopoldina). O erro fica em torno de 1 a 3 km: serve para
  ordenar "mais perto primeiro", mas não para guiar alguém. Por isso o app mostra a distância
  "em linha reta" e o botão "Como chegar" usa o **endereço**, que é exato.
- A página da Prefeitura repete para o CAPS AD III Butantã o CEP do CAPS AD II Vila Madalena
  (05438-100). O CSV mantém o texto oficial.

## Pendências (equipe Banco)

1. Conferir a posição das 5 UBS marcadas como `conferir` (endereço mudou em 2026).
2. Completar os telefones (e conferir os endereços) das UBS das regiões Centro, Leste, Norte,
   Oeste e Sudeste, usando as páginas das outras Coordenadorias Regionais de Saúde no site da
   Prefeitura.
3. Trocar as posições aproximadas dos CAPS AD pelas exatas (por exemplo, conferindo cada endereço
   no GeoSampa) e mudar a coluna `coordenada` para `exata`.
4. Incluir a UBS Jardim Kioto e a UBS Vila Rubi (Capela do Socorro), que aparecem na página da
   Prefeitura, mas ainda não estão na camada do GeoSampa.

Para aplicar uma correção: edite o CSV e rode `python dados_iniciais.py`. A unidade com o mesmo
nome e tipo é **atualizada**, sem duplicar.
