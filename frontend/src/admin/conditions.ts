// Settings that depend on another setting.
//
// A form control with
//
//   data-milton-show-when='{"field": "autoplay", "values": ["true"]}'
//
// is shown only while the field of that name, in the same form, has one of
// the values. What is hidden is the control's box in the form: its row, or
// its part of a row that holds several fields. A row whose fields are all
// hidden is hidden as well, and so is a fieldset whose rows all are, so that
// settings that belong together come and go as a group.
//
// A hidden control is still submitted and keeps its value.

const ATTRIBUTE = 'data-milton-show-when';
const HIDDEN = 'milton-admin-hidden';

interface Condition {
  field: string;
  values: string[];
}

function readCondition(control: Element): Condition | undefined {
  try {
    const condition = JSON.parse(control.getAttribute(ATTRIBUTE) ?? '') as Condition;
    return typeof condition.field === 'string' && Array.isArray(condition.values) ? condition : undefined;
  } catch {
    return undefined;
  }
}

/** The value a field would be submitted with; "" for an unticked checkbox. */
function valueOf(form: HTMLFormElement, name: string): string {
  const control = form.elements.namedItem(name);
  if (control instanceof HTMLInputElement && control.type === 'checkbox') {
    return control.checked ? control.value : '';
  }
  if (control instanceof RadioNodeList || control instanceof HTMLInputElement) {
    return control.value;
  }
  if (control instanceof HTMLSelectElement || control instanceof HTMLTextAreaElement) {
    return control.value;
  }
  return '';
}

/** The part of the form that holds one field with its label and help text. */
function boxOf(control: Element): Element | null {
  const box = control.closest('.fieldBox');
  if (!box) {
    return control.closest('.form-row');
  }
  // Some Django versions wrap the box and its help text in a plain <div>.
  const parent = box.parentElement;
  return parent && !parent.matches('.form-row, .form-multiline') ? parent : box;
}

const isHidden = (element: Element): boolean => element.closest(`.${HIDDEN}`) !== null;

export function applyConditions(root: ParentNode = document): void {
  const rows = new Set<Element>();
  const fieldsets = new Set<Element>();

  for (const control of root.querySelectorAll(`[${ATTRIBUTE}]`)) {
    const condition = readCondition(control);
    const form = control.closest('form');
    const box = boxOf(control);
    if (!condition || !form || !box) {
      continue;
    }
    box.classList.toggle(HIDDEN, !condition.values.includes(valueOf(form, condition.field)));

    const row = control.closest('.form-row');
    if (row && row !== box) {
      rows.add(row);
    }
    const fieldset = control.closest('fieldset');
    if (fieldset) {
      fieldsets.add(fieldset);
    }
  }

  for (const row of rows) {
    const boxes = [...row.querySelectorAll('.fieldBox')];
    row.classList.toggle(HIDDEN, boxes.length > 0 && boxes.every(isHidden));
  }
  for (const fieldset of fieldsets) {
    fieldset.classList.remove(HIDDEN);
    const fieldRows = [...fieldset.querySelectorAll('.form-row')];
    fieldset.classList.toggle(HIDDEN, fieldRows.length > 0 && fieldRows.every(isHidden));
  }
}

export function watchConditions(): void {
  applyConditions();
  document.addEventListener('change', () => applyConditions());
}
