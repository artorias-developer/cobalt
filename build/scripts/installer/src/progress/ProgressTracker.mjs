/*
 * Copyright (C) 2026 Artorias
 * Author: Artorias
 * Repository: https://github.com/artorias-developer/cobalt
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */

/**
 * Tracks weighted installation phases. The percentage only changes when a real unit of work is reported as completed.
 * {@link ProgressRenderer} shows it.
 */
export class ProgressTracker {
  /**
   * Creates a tracker from phase definitions.
   *
   * @param {object[]} phaseDefinitions - Phases with id (string), label (string) and weight (number).
   * @returns {ProgressTracker} A new tracker instance.
   */
  constructor(phaseDefinitions) {
    this.phases = phaseDefinitions.map((phaseDefinition) => ({
      ...phaseDefinition,
      total: 1,
      done: 0,
    }));
    this.currentPhaseId = null;
    this.detail = "";
  }

  /**
   * Finds a phase by identifier.
   *
   * @param {string} phaseId - Phase identifier.
   * @returns {object} The matching phase.
   */
  getPhase(phaseId) {
    return this.phases.find((phase) => phase.id === phaseId);
  }

  /**
   * Marks a phase as the current one.
   *
   * @param {string} phaseId - Phase identifier.
   * @param {string|undefined} label - Optional replacement label.
   * @returns {void} Nothing.
   */
  start(phaseId, label) {
    this.currentPhaseId = phaseId;
    this.detail = "";
    if (label) this.getPhase(phaseId).label = label;
  }

  /**
   * Sets how many units of work a phase contains.
   *
   * @param {string} phaseId - Phase identifier.
   * @param {number} total - Number of units.
   * @returns {void} Nothing.
   */
  setTotal(phaseId, total) {
    const phase = this.getPhase(phaseId);
    phase.total = Math.max(1, total);
    phase.done = Math.min(phase.done, phase.total);
  }

  /**
   * Sets completed units for a phase. Progress never moves backwards.
   *
   * @param {string} phaseId - Phase identifier.
   * @param {number} done - Completed units.
   * @returns {void} Nothing.
   */
  setDone(phaseId, done) {
    const phase = this.getPhase(phaseId);
    phase.done = Math.max(phase.done, Math.min(done, phase.total));
  }

  /**
   * Adds completed units to a phase.
   *
   * @param {string} phaseId - Phase identifier.
   * @param {number} amount - Units to add.
   * @returns {void} Nothing.
   */
  advance(phaseId, amount = 1) {
    this.setDone(phaseId, this.getPhase(phaseId).done + amount);
  }

  /**
   * Marks a phase as fully completed.
   *
   * @param {string} phaseId - Phase identifier.
   * @returns {void} Nothing.
   */
  finish(phaseId) {
    const phase = this.getPhase(phaseId);
    phase.done = phase.total;
  }

  /**
   * Overall completion percentage based on phase weights.
   *
   * @returns {number} A value between 0 and 100.
   */
  get percent() {
    const totalWeight = this.phases.reduce((sum, phase) => sum + phase.weight, 0);
    const completedWeight = this.phases.reduce(
      (sum, phase) => sum + (phase.weight * phase.done) / phase.total,
      0,
    );
    return totalWeight ? (completedWeight / totalWeight) * 100 : 0;
  }

  /**
   * Human-readable description of the current activity.
   *
   * @returns {string} The label with counters and detail.
   */
  get label() {
    const phase = this.currentPhaseId ? this.getPhase(this.currentPhaseId) : null;
    if (!phase) return "Preparing";

    let text = phase.label;
    if (phase.total > 1) {
      text += ` (${Math.min(phase.total, Math.floor(phase.done + 1e-9))}/${phase.total})`;
    }
    if (this.detail) text += ` · ${this.detail}`;
    return text;
  }
}