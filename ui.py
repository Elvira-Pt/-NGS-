import streamlit as st
import pandas as pd
import io
from db import *

st.set_page_config(layout="wide")

def show_clusters(exp_id):
    clusters = get_clusters(exp_id)

    new_cl = st.text_input("Новый кластер", key=f"new_cl_{exp_id}")
    if st.button("➕ Добавить кластер", key=f"add_cl_{exp_id}", use_container_width=True):
        if new_cl:
            add_cluster(exp_id, new_cl)
            st.rerun()

    if not clusters:
        st.caption("Нет кластеров")
    else:
        for cl in clusters:
            view_state_key = f"view_cl_{cl.id}"
            edit_state_key = f"edit_cl_{cl.id}_state"
            if view_state_key not in st.session_state:
                st.session_state[view_state_key] = False
            if edit_state_key not in st.session_state:
                st.session_state[edit_state_key] = False

            cols = st.columns([6, 0.7, 0.7, 0.7, 0.7])
            cols[0].write(f"📌 {cl.name}")

            if cols[1].button("👁️", key=f"view_btn_cl_{cl.id}", use_container_width=True):
                st.session_state[view_state_key] = not st.session_state[view_state_key]
                st.rerun()
            if cols[2].button("✏️", key=f"edit_btn_cl_{cl.id}", use_container_width=True):
                st.session_state[edit_state_key] = True
                st.rerun()

            excel_data, excel_filename = get_cluster_excel(cl.id)
            if excel_data:
                with cols[3]:
                    st.download_button(
                        label="📥",
                        data=excel_data,
                        file_name=excel_filename or f"{cl.name}.xlsx",
                        key=f"download_cl_{cl.id}",
                        use_container_width=True
                    )
            else:
                cols[3].write("")

            if cols[4].button("🗑️", key=f"del_cl_{cl.id}", use_container_width=True):
                delete_cluster(cl.id)
                st.rerun()

            if st.session_state[view_state_key]:
                excel_bytes, _ = get_cluster_excel(cl.id)
                if excel_bytes:
                    df = pd.read_excel(io.BytesIO(excel_bytes))
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("Excel-файл не загружен")

            if st.session_state[edit_state_key]:
                with st.expander(f"Загрузить Excel для {cl.name}", expanded=True):
                    uploaded_file = st.file_uploader(
                        "Выберите .xlsx файл",
                        type=["xlsx"],
                        key=f"upload_{cl.id}"
                    )
                    col_upd, col_cancel = st.columns(2)
                    with col_upd:
                        if st.button("💾 Сохранить", key=f"save_cl_{cl.id}", use_container_width=True):
                            if uploaded_file:
                                update_cluster_excel(cl.id, uploaded_file.getvalue(), uploaded_file.name)
                                st.session_state[edit_state_key] = False
                                st.rerun()
                            else:
                                st.error("Файл не выбран")
                    with col_cancel:
                        if st.button("❌ Отмена", key=f"cancel_edit_cl_{cl.id}", use_container_width=True):
                            st.session_state[edit_state_key] = False
                            st.rerun()

# ========== ОСНОВНОЙ ИНТЕРФЕЙС ==========
tab1, tab2, tab3 = st.tabs(["Главная", "Входные данные", "Результаты"])

with tab1:
    st.write("Веб-ориентированная база данных для хранения вирусных последовательностей RdRp и результатов дизайна праймеров для NGS")

with tab2:
    st.write("Входные данные")
    data_type = st.radio(
        "Выберите тип данных:",
        ["Таксономия (Excel)", "RdRp_AA (FASTA)", "RdRp_NT (FASTA)"],
        horizontal=True
    )

    if data_type == "Таксономия (Excel)":
        st.subheader("📊 Таксономия – Excel файлы")
        with st.expander("➕ Добавить новый файл", expanded=False):
            file_name = st.text_input("Название (как будет отображаться)", key="tax_name_input")
            uploaded_file = st.file_uploader("Выберите Excel файл (.xlsx)", type=["xlsx"], key="tax_upload")
            if st.button("Сохранить", key="tax_save", use_container_width=True):
                if file_name and uploaded_file:
                    add_taxonomy_file(file_name, uploaded_file.getvalue(), uploaded_file.name)
                    st.success("Файл добавлен")
                    st.rerun()
                else:
                    st.error("Заполните название и выберите файл")
        tax_files = get_taxonomy_files()
        if not tax_files:
            st.info("Нет загруженных файлов таксономии")
        else:
            for f in tax_files:
                view_state_key = f"tax_view_state_{f.id}"
                if view_state_key not in st.session_state:
                    st.session_state[view_state_key] = False

                cols = st.columns([4, 1, 1, 1])
                cols[0].write(f"📁 **{f.name}**  (ориг. {f.filename})")
                if cols[1].button("👁️ Просмотр", key=f"tax_view_btn_{f.id}", use_container_width=True):
                    st.session_state[view_state_key] = not st.session_state[view_state_key]
                    st.rerun()
                data_bytes, orig_name = get_taxonomy_file_data(f.id)
                if data_bytes:
                    cols[2].download_button(
                        label="📥 Скачать",
                        data=data_bytes,
                        file_name=orig_name,
                        key=f"tax_dl_{f.id}",
                        use_container_width=True
                    )
                if cols[3].button("🗑️ Удалить", key=f"tax_del_{f.id}", use_container_width=True):
                    delete_taxonomy_file(f.id)
                    st.rerun()
                if st.session_state[view_state_key]:
                    df = pd.read_excel(io.BytesIO(data_bytes))
                    st.dataframe(df, use_container_width=True)

    elif data_type == "RdRp_AA (FASTA)":
        st.subheader("🧬 RdRp_AA – FASTA файлы (аминокислоты)")
        with st.expander("➕ Добавить новый FASTA", expanded=False):
            file_name = st.text_input("Название", key="aa_name_input")
            uploaded_file = st.file_uploader("Выберите FASTA файл (.fasta, .fa)", type=["fasta", "fa"], key="aa_upload")
            if st.button("Сохранить", key="aa_save", use_container_width=True):
                if file_name and uploaded_file:
                    add_rdrp_aa_file(file_name, uploaded_file.getvalue(), uploaded_file.name)
                    st.success("Файл добавлен")
                    st.rerun()
                else:
                    st.error("Заполните название и выберите файл")
        aa_files = get_rdrp_aa_files()
        if not aa_files:
            st.info("Нет загруженных FASTA файлов RdRp_AA")
        else:
            for f in aa_files:
                view_state_key = f"aa_view_state_{f.id}"
                if view_state_key not in st.session_state:
                    st.session_state[view_state_key] = False

                cols = st.columns([4, 1, 1, 1])
                cols[0].write(f"🧬 **{f.name}**  (ориг. {f.filename})")
                if cols[1].button("👁️ Просмотр", key=f"aa_view_btn_{f.id}", use_container_width=True):
                    st.session_state[view_state_key] = not st.session_state[view_state_key]
                    st.rerun()
                data_bytes, orig_name = get_rdrp_aa_file_data(f.id)
                if data_bytes:
                    cols[2].download_button(
                        label="📥 Скачать",
                        data=data_bytes,
                        file_name=orig_name,
                        key=f"aa_dl_{f.id}",
                        use_container_width=True
                    )
                if cols[3].button("🗑️ Удалить", key=f"aa_del_{f.id}", use_container_width=True):
                    delete_rdrp_aa_file(f.id)
                    st.rerun()
                if st.session_state[view_state_key]:
                    try:
                        text_content = data_bytes.decode("utf-8")
                    except:
                        text_content = "Ошибка декодирования файла"
                    st.text_area("Содержимое FASTA", text_content, height=300, key=f"aa_text_{f.id}")

    else:  # RdRp_NT
        st.subheader("🧬 RdRp_NT – FASTA файлы (нуклеотиды)")
        with st.expander("➕ Добавить новый FASTA", expanded=False):
            file_name = st.text_input("Название", key="nt_name_input")
            uploaded_file = st.file_uploader("Выберите FASTA файл (.fasta, .fa)", type=["fasta", "fa"], key="nt_upload")
            if st.button("Сохранить", key="nt_save", use_container_width=True):
                if file_name and uploaded_file:
                    add_rdrp_nt_file(file_name, uploaded_file.getvalue(), uploaded_file.name)
                    st.success("Файл добавлен")
                    st.rerun()
                else:
                    st.error("Заполните название и выберите файл")
        nt_files = get_rdrp_nt_files()
        if not nt_files:
            st.info("Нет загруженных FASTA файлов RdRp_NT")
        else:
            for f in nt_files:
                view_state_key = f"nt_view_state_{f.id}"
                if view_state_key not in st.session_state:
                    st.session_state[view_state_key] = False

                cols = st.columns([4, 1, 1, 1])
                cols[0].write(f"🧬 **{f.name}**  (ориг. {f.filename})")
                if cols[1].button("👁️ Просмотр", key=f"nt_view_btn_{f.id}", use_container_width=True):
                    st.session_state[view_state_key] = not st.session_state[view_state_key]
                    st.rerun()
                data_bytes, orig_name = get_rdrp_nt_file_data(f.id)
                if data_bytes:
                    cols[2].download_button(
                        label="📥 Скачать",
                        data=data_bytes,
                        file_name=orig_name,
                        key=f"nt_dl_{f.id}",
                        use_container_width=True
                    )
                if cols[3].button("🗑️ Удалить", key=f"nt_del_{f.id}", use_container_width=True):
                    delete_rdrp_nt_file(f.id)
                    st.rerun()
                if st.session_state[view_state_key]:
                    try:
                        text_content = data_bytes.decode("utf-8")
                    except:
                        text_content = "Ошибка декодирования файла"
                    st.text_area("Содержимое FASTA", text_content, height=300, key=f"nt_text_{f.id}")

with tab3:
    st.write("Результаты")
    with st.sidebar:
        st.header("➕ Новый проект")
        new_proj = st.text_input("Название проекта")
        if st.button("Создать проект", use_container_width=True):
            if new_proj:
                add_project(new_proj)
                st.rerun()

    projects = get_projects()
    if not projects:
        st.info("Нет проектов. Создайте первый проект в боковой панели.")
    else:
        for proj in projects:
            col_left, col_right = st.columns([0.95, 0.05])
            with col_right:
                if st.button("❌", key=f"del_proj_{proj.id}", use_container_width=True):
                    delete_project(proj.id)
                    st.rerun()
            with col_left:
                with st.expander(f"📁 {proj.name}", expanded=False):
                    experiments = get_experiments(proj.id)
                    with st.container():
                        new_exp = st.text_input("Новый эксперимент", key=f"new_exp_{proj.id}")
                        if st.button("➕ Добавить эксперимент", key=f"add_exp_{proj.id}", use_container_width=True):
                            if new_exp:
                                add_experiment(proj.id, new_exp)
                                st.rerun()
                    if not experiments:
                        st.caption("Нет экспериментов")
                    else:
                        for exp in experiments:
                            edit_key = f"is_editing_exp_{exp.id}"
                            if edit_key not in st.session_state:
                                st.session_state[edit_key] = False

                            col1, col2, col3 = st.columns([0.85, 0.075, 0.075])
                            with col2:
                                if st.button("✏️", key=f"edit_exp_{exp.id}", use_container_width=True):
                                    st.session_state[edit_key] = True
                                    st.rerun()
                            with col3:
                                if st.button("❌", key=f"del_exp_{exp.id}", use_container_width=True):
                                    delete_experiment(exp.id)
                                    st.rerun()
                            with col1:
                                if st.session_state[edit_key]:
                                    new_name = st.text_input(
                                        "Новое название эксперимента",
                                        value=exp.name,
                                        key=f"rename_{exp.id}"
                                    )
                                    col_save, col_cancel = st.columns(2)
                                    with col_save:
                                        if st.button("💾 Сохранить", key=f"save_exp_{exp.id}", use_container_width=True):
                                            sess = Session()
                                            e = sess.query(Experiment).get(exp.id)
                                            e.name = new_name
                                            sess.commit()
                                            sess.close()
                                            st.session_state[edit_key] = False
                                            st.rerun()
                                    with col_cancel:
                                        if st.button("❌ Отмена", key=f"cancel_exp_{exp.id}", use_container_width=True):
                                            st.session_state[edit_key] = False
                                            st.rerun()
                                    show_clusters(exp.id)
                                else:
                                    with st.expander(f"🔬 {exp.name}", expanded=False):
                                        show_clusters(exp.id)