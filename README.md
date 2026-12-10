# devflow

Mi flujo de desarrollo para Claude Code. No reimplementa nada: orquesta cuatro plugins de la
comunidad y decide cuál es dueño de cada fase, con hooks que verifican calidad en Python y TypeScript.

```
1. DISEÑO          EGM: brainstorm → draft → review (contexto limpio) → resolve → spec aprobada
                   Ponytail apagado
2. PLAN            Superpowers writing-plans sobre la spec (cada tarea cita su sección de la spec)
                   + revisión del plan con EGM review-loop
3. IMPLEMENTACIÓN  Superpowers: worktree + TDD + un subagente por tarea, Ponytail encendido
                   Revisión por tarea: cumplimiento de spec → calidad → sobreingeniería (/ponytail-review)
4. CIERRE          verificación → /egm:egm-drift-report → /ponytail:ponytail-debt → PR listo (no draft)
5. REVISIÓN PR     /code-review → correcciones → merge con aprobación
```

## Instalación (en cada computador)

Requisitos: Claude Code, `git`, `python3` (los hooks son Python sin dependencias).

```bash
git clone https://github.com/jonathandguerrero/devflow.git
cd devflow
bash install.sh jonathandguerrero/devflow
```

O a mano, dentro de Claude Code:

```
/plugin marketplace add google/elephant-goldfish-model
/plugin marketplace add DietrichGebert/ponytail
/plugin marketplace add jonathandguerrero/devflow
/plugin install superpowers@claude-plugins-official
/plugin install code-review@claude-plugins-official
/plugin install egm@egm
/plugin install ponytail@ponytail
/plugin install devflow@jonathan-devflow
```

Después: sesión nueva y `/devflow:doctor`.

## Uso

| Comando | Qué hace |
|---|---|
| `/devflow:devflow` | Punto de entrada. Elige la ruta (trivial / small / feature) y retoma trabajo en curso. También se activa solo cuando pides construir algo |
| `/devflow:design` | Fase 1 con EGM |
| `/devflow:plan` | Fase 2 con Superpowers |
| `/devflow:build` | Fase 3 con Superpowers + Ponytail |
| `/devflow:ship` | Fases 4 y 5: drift, deuda, PR y /code-review |
| `/devflow:doctor` | Verifica dependencias y herramientas locales |

Cada feature deja en el proyecto:

```
docs/designs/<slug>.md        spec aprobada (EGM)
docs/plans/<slug>.plan.md     plan (Superpowers)
docs/devflow/<slug>.md        tracker de fases, decisiones y registro de atajos
```

El tracker es lo que permite retomar el trabajo en otra sesión o en otro computador: el hook de
inicio de sesión detecta los trackers con `status: in-progress` y se los recuerda a Claude.

## Hooks

| Evento | Qué corre | Si falla |
|---|---|---|
| SessionStart | Inyecta las reglas de propiedad de fases y lista el trabajo en curso | — |
| PostToolUse (Write/Edit) | `ruff check` en `.py`; biome o eslint del proyecto en `.ts/.tsx/.js` | Claude ve el error y lo corrige |
| Stop | Sobre los archivos sin commitear: `ruff` + `pytest -x`; `tsc --noEmit` + `vitest related` | Bloquea el cierre del turno una vez con la salida |

Las herramientas que no estén instaladas se saltan sin error. Ambos checks se pueden apagar en
`/config` (opciones `stop_checks` y `edit_checks` del plugin).

## Mantenimiento

- **Los nombres de comandos de otros plugins viven solo en** `skills/devflow/references/tools.md`.
  Si un plugin renombra algo, se arregla ahí.
- **Versiones:** sube `version` en `.claude-plugin/plugin.json`, anota el cambio en `CHANGELOG.md`
  y crea el tag `devflow--v<versión>` (`claude plugin tag --push` desde la raíz).
  En otro computador: `claude plugin marketplace update jonathan-devflow` y `/reload-plugins`.
- **Desarrollo local:** `claude --plugin-dir .` carga esta copia sin instalarla;
  `claude plugin validate .` valida manifiestos.

## Por qué las dependencias no van en `plugin.json`

Claude Code permite declarar `dependencies` entre marketplaces, pero si una no se puede resolver
el plugin entero deja de cargar. Por eso `install.sh` instala las dependencias y `/devflow:doctor`
las verifica, sin bloquear devflow.
