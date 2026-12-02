<control type="group">
    <visible>String.IsEmpty(Window.Property(use_solid_background))</visible>
    <control type="image">
        <visible>String.IsEmpty(Window.Property(use_bg_fallback)){% if not theme.background.black_base %} + String.IsEmpty(Window.Property(dynamic_backgrounds)){% endif %}</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <texture background="true">script.plex/home/background-fallback_black.png</texture>
    </control>
    <control type="image">
        <visible>!String.IsEmpty(Window.Property(use_bg_fallback))</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <texture background="true"{% if theme.background.diffuse %} diffuse="{{ theme.background.diffuse }}"{% endif %}>{{ theme.background.fallback }}</texture>
        {% include "includes/scale_background.xml.tpl" %}
    </control>
    {# The previous backdrop, kept under the one that fades in. Without theme.background.previous_layer it is
       only drawn while there is no cross-fading backdrop (cross-fade switched off in the settings): the layer
       above cross-fades by itself, and three screen-sized layers per frame are more than a small GPU can
       draw at 4K. #}
    <control type="image">
        <visible>!String.IsEmpty(Window.Property(dynamic_backgrounds)){% if not theme.background.previous_layer %} + String.IsEmpty(Window.Property(background)){% endif %}</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <texture background="true"{% if theme.background.diffuse %} diffuse="{{ theme.background.diffuse }}"{% endif %} fallback="script.plex/home/background-fallback_black.png">$INFO[Window.Property(background_static)]</texture>
        {% include "includes/scale_background.xml.tpl" %}
    </control>
    <control type="image">
        <visible>!String.IsEmpty(Window.Property(dynamic_backgrounds))</visible>
        <posx>0</posx>
        <posy>0</posy>
        <width>1920</width>
        <height>1080</height>
        <fadetime>1000</fadetime>
        <texture background="true"{% if theme.background.diffuse %} diffuse="{{ theme.background.diffuse }}"{% endif %}>{{ background_source|default("$INFO[Window.Property(background)]") }}</texture>
        {% include "includes/scale_background.xml.tpl" %}
    </control>
</control>