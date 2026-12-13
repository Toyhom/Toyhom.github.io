<div class="publication-list">
{% assign representative_publications = site.data.publications | where: "category", "representative" %}
{% assign other_publications = site.data.publications | where: "category", "other" %}
{% assign preprint_publications = site.data.publications | where: "category", "preprint" %}

  <section class="publication-section publication-section--featured">
    <div class="publication-section__header">
      <h3 class="publication-section__title">Selected Publications</h3>
      <span class="publication-section__count">{{ representative_publications | size }} papers</span>
    </div>
    {% for pub in representative_publications %}
      {% include publication-card.html pub=pub %}
    {% endfor %}
  </section>

  <section class="publication-section publication-section--other">
    <div class="publication-section__header">
      <h3 class="publication-section__title">Other Publications</h3>
      <span class="publication-section__count">{{ other_publications | size }} papers</span>
    </div>
    {% for pub in other_publications %}
      {% include publication-card.html pub=pub %}
    {% endfor %}
  </section>

  <section class="publication-section publication-section--preprint">
    <div class="publication-section__header">
      <h3 class="publication-section__title">Preprints</h3>
      <span class="publication-section__count">{{ preprint_publications | size }} papers</span>
    </div>
    {% for pub in preprint_publications %}
      {% include publication-card.html pub=pub %}
    {% endfor %}
  </section>
</div>
