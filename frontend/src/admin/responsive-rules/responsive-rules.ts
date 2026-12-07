import { INode, resolve } from 'aurelia';

import styles from './responsive-rules.scss?inline';
import template from './responsive-rules.template.html?raw';

type Value = string | number | boolean | null;

interface Setting {
  name: string;
  label: string;
  kind: 'choice' | 'number' | 'boolean';
  choices: [Value, string][];
  unit: string;
  minimum: number;
  maximum: number | null;
}

interface Breakpoint {
  name: string;
  label: string;
}

interface Choice {
  value: Value;
  label: string;
}

interface Line {
  /** The name of the line's setting. */
  name: string;
  setting: Setting;
  value: Value;
  choices: Choice[];
  /** The settings the line can be changed to: its own and those its rule does not use. */
  available: Setting[];
}

interface Rule {
  breakpoint: string;
  appliesTo: string;
  lines: Line[];
  canAdd: boolean;
  /** Another rule is for the same screens, which the form will not accept. */
  duplicate: boolean;
}

interface StoredRule {
  breakpoint: string;
  applies_to: string;
  settings: Record<string, Value>;
}

type Labels = Record<
  | 'breakpoint'
  | 'appliesTo'
  | 'setting'
  | 'value'
  | 'addRule'
  | 'removeRule'
  | 'addSetting'
  | 'removeSetting'
  | 'duplicate'
  | 'empty'
  | 'yes'
  | 'no',
  string
>;

interface Schema {
  breakpoints: Breakpoint[];
  appliesTo: [string, string][];
  settings: Setting[];
  labels: Partial<Labels>;
}

/**
 * <milton-responsive-rules>
 *   <textarea name="responsive_rules">[{"breakpoint": "md", "applies_to": "lower", "settings": {…}}]</textarea>
 *   <script type="application/json">{"breakpoints": […], "appliesTo": […], "settings": […], "labels": {…}}</script>
 * </milton-responsive-rules>
 *
 * Edits a plugin's responsive rules: a list of rules, each a breakpoint,
 * which of its screens the rule is for, and lines of settings with their
 * values. The textarea stays in the page and is what the form submits; it is
 * not shown, because the element's shadow root has no slot for it. The script
 * lists the breakpoints and the settings there are, with the kind of value
 * each takes.
 *
 * The selects are not bound in both directions: a line's select offers the
 * settings no other line of its rule has, so its options change with the
 * other lines, and a two-way binding would then read a selection back that
 * nobody made.
 */
export class MiltonResponsiveRules {
  static template = `<style>${styles}</style>${template}`;
  static shadowOptions = { mode: 'open' as const };

  rules: Rule[] = [];
  breakpoints: Breakpoint[] = [];
  appliesTo: Choice[] = [];
  labels: Labels = {
    breakpoint: '',
    appliesTo: '',
    setting: '',
    value: '',
    addRule: '',
    removeRule: '',
    addSetting: '',
    removeSetting: '',
    duplicate: '',
    empty: '',
    yes: '',
    no: '',
  };

  private readonly host = resolve(INode) as HTMLElement;
  private settings: Setting[] = [];

  binding(): void {
    // Not by its type: jQuery gives a script another one while it moves it.
    const schema = this.readJson<Schema>('script');
    this.breakpoints = schema?.breakpoints ?? [];
    this.appliesTo = (schema?.appliesTo ?? []).map(([value, label]) => ({ value, label }));
    this.settings = schema?.settings ?? [];
    this.labels = { ...this.labels, ...schema?.labels };

    const stored = this.readJson<StoredRule[]>('textarea');
    const known = new Set(this.breakpoints.map((breakpoint) => breakpoint.name));
    this.rules = (Array.isArray(stored) ? stored : [])
      // Rules for breakpoints that are gone are dropped when the form is saved.
      .filter((rule) => rule && known.has(rule.breakpoint) && typeof rule.settings === 'object')
      .map((rule) => ({
        breakpoint: rule.breakpoint,
        appliesTo: rule.applies_to || 'lower',
        lines: Object.entries(rule.settings ?? {})
          .map(([name, value]) => [this.settings.find((setting) => setting.name === name), value] as const)
          .filter((entry): entry is [Setting, Value] => entry[0] !== undefined)
          .map(([setting, value]) => this.makeLine(setting, value)),
        canAdd: false,
        duplicate: false,
      }));
    this.refresh();
  }

  /** A rule for screens no other rule is for yet, with its first setting. */
  addRule(): void {
    const used = new Set(this.rules.map((rule) => `${rule.breakpoint} ${rule.appliesTo}`));
    let breakpoint = this.breakpoints[0]?.name ?? '';
    let appliesTo = String(this.appliesTo[0]?.value ?? 'lower');
    search: for (const choice of this.appliesTo) {
      for (const candidate of this.breakpoints) {
        if (!used.has(`${candidate.name} ${choice.value}`)) {
          breakpoint = candidate.name;
          appliesTo = String(choice.value);
          break search;
        }
      }
    }
    const rule: Rule = { breakpoint, appliesTo, lines: [], canAdd: false, duplicate: false };
    if (this.settings[0]) {
      rule.lines.push(this.makeLine(this.settings[0]));
    }
    this.rules.push(rule);
    this.changed();
  }

  removeRule(rule: Rule): void {
    this.rules.splice(this.rules.indexOf(rule), 1);
    this.changed();
  }

  setBreakpoint(rule: Rule, name: string): void {
    rule.breakpoint = name;
    this.changed();
  }

  setAppliesTo(rule: Rule, value: string): void {
    rule.appliesTo = value;
    this.changed();
  }

  addLine(rule: Rule): void {
    const setting = this.unused(rule)[0];
    if (setting) {
      rule.lines.push(this.makeLine(setting));
      this.changed();
    }
  }

  removeLine(rule: Rule, line: Line): void {
    rule.lines.splice(rule.lines.indexOf(line), 1);
    this.changed();
  }

  /** Another setting was chosen for a line: it starts with that one's first value. */
  rename(line: Line, name: string): void {
    const setting = this.settings.find((candidate) => candidate.name === name);
    if (setting && setting !== line.setting) {
      Object.assign(line, this.makeLine(setting));
      this.changed();
    }
  }

  /** One of a line's choices was picked. */
  choose(line: Line, index: number): void {
    const choice = line.choices[index];
    if (choice) {
      this.setValue(line, choice.value);
    }
  }

  setValue(line: Line, value: Value): void {
    line.value = value;
    this.write();
  }

  private changed(): void {
    this.refresh();
    this.write();
  }

  private makeLine(setting: Setting, value?: Value): Line {
    const choices = this.choicesOf(setting);
    return {
      name: setting.name,
      setting,
      choices,
      value: value ?? (setting.kind === 'number' ? setting.minimum : (choices[0]?.value ?? null)),
      available: [],
    };
  }

  private choicesOf(setting: Setting): Choice[] {
    if (setting.kind === 'boolean') {
      return [
        { value: true, label: this.labels.yes },
        { value: false, label: this.labels.no },
      ];
    }
    return setting.choices.map(([value, label]) => ({ value, label }));
  }

  private unused(rule: Rule): Setting[] {
    const used = new Set(rule.lines.map((line) => line.name));
    return this.settings.filter((setting) => !used.has(setting.name));
  }

  private refresh(): void {
    const screens = new Map<string, number>();
    for (const rule of this.rules) {
      const key = `${rule.breakpoint} ${rule.appliesTo}`;
      screens.set(key, (screens.get(key) ?? 0) + 1);
    }
    for (const rule of this.rules) {
      const unused = this.unused(rule);
      for (const line of rule.lines) {
        // In the order of the schema, whichever the line has now.
        line.available = this.settings.filter((setting) => setting === line.setting || unused.includes(setting));
      }
      rule.canAdd = unused.length > 0;
      rule.duplicate = (screens.get(`${rule.breakpoint} ${rule.appliesTo}`) ?? 0) > 1;
    }
  }

  private write(): void {
    const textarea = this.host.querySelector<HTMLTextAreaElement>(':scope > textarea');
    if (!textarea) {
      return;
    }
    const rules: StoredRule[] = this.rules.map((rule) => {
      const settings: Record<string, Value> = {};
      for (const line of rule.lines) {
        settings[line.name] = line.setting.kind === 'number' ? toNumber(line.value) : line.value;
      }
      return { breakpoint: rule.breakpoint, applies_to: rule.appliesTo, settings };
    });
    textarea.value = JSON.stringify(rules);
    textarea.dispatchEvent(new Event('change', { bubbles: true }));
  }

  private readJson<T>(selector: string): T | undefined {
    const element = this.host.querySelector<HTMLElement>(`:scope > ${selector}`);
    const text = element instanceof HTMLTextAreaElement ? element.value : element?.textContent;
    try {
      const value = JSON.parse(text || 'null') as T | null;
      return value !== null && typeof value === 'object' ? value : undefined;
    } catch {
      return undefined;
    }
  }
}

/** A whole number, or null where there is none, which the form then asks for. */
function toNumber(value: Value): number | null {
  const number = typeof value === 'number' ? value : Number.parseInt(String(value ?? ''), 10);
  return Number.isFinite(number) ? number : null;
}
