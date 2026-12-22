{% assign selected_papers = site.data.publications | where: "category", "representative" %}
<div class="publication-list">
  {% for pub in selected_papers %}
    {% include publication-card.html pub=pub %}
  {% endfor %}
</div>
