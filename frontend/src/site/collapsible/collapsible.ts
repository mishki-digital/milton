import { INode, resolve } from 'aurelia';

import styles from './collapsible.scss?inline';
import template from './collapsible.template.html?raw';

/** An attribute counts as set when present, whatever its value. */
const fromAttribute = (value: unknown): boolean =>
  value === true || value === '' || (typeof value === 'string' && value !== 'false');

type CollapsibleElement = HTMLElement & { open: boolean };

/**
 * <milton-collapsible open group="faq" id="shipping">
 *   <div slot="trigger">…</div>
 *   …content…
 * </milton-collapsible>
 *
 * Only the mechanics live here: the open state, the height transition, the
 * accordion behaviour of a group and the link to the page address. How the
 * trigger and content look is up to the project.
 */
export class MiltonCollapsible {
  static template = `<style>${styles}</style>${template}`;
  static shadowOptions = { mode: 'open' as const };
  static bindables = {
    open: { set: fromAttribute },
    group: {},
  };

  /** Whether the content is shown. Reflected to the `open` attribute. */
  open = false;
  /** Collapsibles sharing a group close each other. */
  group = '';
  /** True once the content is fully open, so it may overflow its box. */
  settled = false;

  private readonly host = resolve(INode) as CollapsibleElement;

  binding(): void {
    if (this.matchesAddress()) {
      this.open = true;
    }
    this.settled = this.open;
  }

  attached(): void {
    this.host.toggleAttribute('open', this.open);
    window.addEventListener('hashchange', this.onHashChange);
  }

  detaching(): void {
    window.removeEventListener('hashchange', this.onHashChange);
  }

  openChanged(open: boolean): void {
    this.settled = false;
    this.host.toggleAttribute('open', open);
    if (open) {
      this.closeOthersInGroup();
    }
    this.host.dispatchEvent(
      new CustomEvent('milton:toggle', { bubbles: true, composed: true, detail: { open } }),
    );
  }

  toggle(): void {
    this.open = !this.open;
    this.updateAddress();
  }

  onTransitionEnd(event: TransitionEvent): void {
    if (event.propertyName === 'grid-template-rows') {
      this.settled = this.open;
    }
  }

  private readonly onHashChange = (): void => {
    if (this.matchesAddress()) {
      this.open = true;
    }
  };

  private matchesAddress(): boolean {
    return this.host.id !== '' && window.location.hash === `#${this.host.id}`;
  }

  /** Keep the page address in step with a collapsible that has an id. */
  private updateAddress(): void {
    const id = this.host.id;
    if (!id) {
      return;
    }
    const url = new URL(window.location.href);
    if (this.open) {
      url.hash = id;
    } else if (url.hash === `#${id}`) {
      url.hash = '';
    } else {
      return;
    }
    window.history.replaceState(window.history.state, '', url);
  }

  private closeOthersInGroup(): void {
    if (!this.group) {
      return;
    }
    const selector = `milton-collapsible[group="${CSS.escape(this.group)}"]`;
    for (const other of document.querySelectorAll<CollapsibleElement>(selector)) {
      if (other !== this.host) {
        other.open = false;
      }
    }
  }
}
