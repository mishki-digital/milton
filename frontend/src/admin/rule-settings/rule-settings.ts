import { INode, resolve } from 'aurelia';

import styles from './rule-settings.scss?inline';
import template from './rule-settings.template.html?raw';

type Value = string | number | boolean | null;

interface Setting {
  name: string;
  label: string;
  kind: 'choice' | 'number' | 'boolean';
  choices: [Value, string][];
  unit: string;
  minimum: number;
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
  /** The settings the line can be changed to: its own and the unused ones. */
  available: Setting[];
}

interface Schema {
  settings: Setting[];
  labels: Record<'setting' | 'value' | 'add' | 'remove' | 'yes' | 'no', string>;
}

/**
 * <milton-rule-settings>
 *   <textarea name="…">{"slides_per_view": "2", "space_between": 10}</textarea>
 *   <script type="application/json">{"settings": […], "labels": {…}}</script>
 * </milton-rule-settings>
 *
 * Edits a JSON object of settings as a list of lines, each a setting and its
 * value. The textarea stays in the page and is what the form submits; it is
 * not shown, because the element's shadow root has no slot for it. The
 * script lists the settings there are, with the kind of value each takes.
 *
 * The selects are not bound in both directions: a line's select offers the
 * settings no other line has, so its options change with the other lines,
 * and a two-way binding would then read a selection back that nobody made.
 *
 * Django's admin adds a line to an inline by copying a template row. A copy
 * of this element starts afresh from the copied textarea, because a shadow
 * root is not copied.
 */
export class MiltonRuleSettings {
  static template = `<style>${styles}</style>${template}`;
  static shadowOptions = { mode: 'open' as const };

  lines: Line[] = [];
  labels: Schema['labels'] = { setting: '', value: '', add: '', remove: '', yes: '', no: '' };
  canAdd = false;

  private readonly host = resolve(INode) as HTMLElement;
  private settings: Setting[] = [];

  binding(): void {
    // Not by its type: while jQuery inserts a copied row, as Django's admin
    // does for a new line of an inline, it gives every script another one.
    const schema = this.readJson<Schema>('script');
    this.settings = schema?.settings ?? [];
    this.labels = { ...this.labels, ...schema?.labels };

    const stored = this.readJson<Record<string, Value>>('textarea') ?? {};
    this.lines = Object.entries(stored)
      .map(([name, value]) => [this.settings.find((setting) => setting.name === name), value] as const)
      .filter((entry): entry is [Setting, Value] => entry[0] !== undefined)
      .map(([setting, value]) => this.makeLine(setting, value));
    this.refresh();
  }

  add(): void {
    const setting = this.unused()[0];
    if (setting) {
      this.lines.push(this.makeLine(setting));
      this.changed();
    }
  }

  remove(line: Line): void {
    this.lines.splice(this.lines.indexOf(line), 1);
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

  private unused(): Setting[] {
    const used = new Set(this.lines.map((line) => line.name));
    return this.settings.filter((setting) => !used.has(setting.name));
  }

  private refresh(): void {
    const unused = this.unused();
    for (const line of this.lines) {
      // In the order of the schema, whichever the line has now.
      line.available = this.settings.filter(
        (setting) => setting === line.setting || unused.includes(setting),
      );
    }
    this.canAdd = unused.length > 0;
  }

  private write(): void {
    const textarea = this.host.querySelector<HTMLTextAreaElement>(':scope > textarea');
    if (!textarea) {
      return;
    }
    const settings: Record<string, Value> = {};
    for (const line of this.lines) {
      settings[line.name] = line.setting.kind === 'number' ? toNumber(line.value) : line.value;
    }
    textarea.value = JSON.stringify(settings);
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
