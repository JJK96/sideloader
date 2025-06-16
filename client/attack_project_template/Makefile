lnk_name:= {{binary[:-4]}}.pdf

all: payload.zip

payload.zip: payload/data/{{binary}} {% for dll in used_libraries %} payload/data/{{ dll }} {% endfor %}
	cd payload && zip -r ../payload.zip *

payload: env
	mkdir -p payload/data

env:
	python -m venv env
	. env/bin/activate && pip install -r requirements.txt

.PHONY: {% for dll in used_libraries %} {{ dll }}/{{ dll }} {% endfor %}

{% for dll in used_libraries %}
{{dll}}/{{dll}}:
	make -C {{dll}}
{% endfor %}

{% for dll in used_libraries %}
payload/data/{{ dll }}: {{dll}}/{{dll}}
	cp $^ $@
{% endfor %}

payload/data/{{binary}}: {{binary}}
	cp $^ $@
