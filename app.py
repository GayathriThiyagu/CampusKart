
import pathlib
import html
import streamlit as st

from database import init_db

from services import (
    seed_demo_data,
    add_book,
    get_books,
    create_request,
    get_requests,
    update_request,
    get_user_books,
    get_dashboard_stats,
    verify_ledger,
    get_ledger,
    search_books,
    return_book,
    get_all_users,
    set_user_role
)
from auth import login_user, register_user, logout_user


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="CampusKart",
    page_icon="📚",
    layout="wide"
)


# ---------------- DATABASE INITIALIZATION ----------------

init_db()
seed_demo_data()


# ---------------- SESSION MANAGEMENT ----------------

if "user" not in st.session_state:
    st.session_state.user = None


# ---------------- CUSTOM CSS ----------------

def inject_css():

    css_path = pathlib.Path("assets/style.css")

    if css_path.exists():

        css = css_path.read_text(encoding="utf-8")

        st.markdown(
            f"<style>{css}</style>",
            unsafe_allow_html=True
        )

    else:

        st.warning("CSS file not found: assets/style.css")


inject_css()


# ---------------- HEADER ----------------

def header():

    st.markdown(
        """
        <div class="hero">
            <div class="brand">📚 CampusKart</div>
            <div class="tagline">
                Your Campus. Your Books. Your Community.
            </div>
            <p class="hero-copy">
                Discover, borrow, lend and share textbooks within your campus.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------- LOGIN AND REGISTRATION ----------------

def auth_screen():

    header()

    left, right = st.columns([1.1, 1])

    with left:

        st.markdown("### A smarter way to share textbooks")

        st.write(
            "CampusKart connects students through a "
            "campus-exclusive textbook lending community."
        )

        st.markdown("""
        - 🔎 Find books by title, author, subject or description
        - 🤝 Request, lend and return textbooks
        - 🧠 Discover relevant books with intelligent search
        - 🔐 Maintain verifiable transaction records
        """)

    with right:

        tab1, tab2 = st.tabs([
            "Sign in",
            "Create account"
        ])

        # ---------------- SIGN IN ----------------

        with tab1:

            with st.form("login_form"):

                email = st.text_input(
                    "College email"
                )

                password = st.text_input(
                    "Password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Sign in",
                    use_container_width=True
                )

                if submitted:

                    user = login_user(
                        email,
                        password
                    )

                    if user:

                        st.session_state.user = user
                        st.rerun()

                    else:

                        st.error(
                            "Invalid email or password."
                        )

        # ---------------- REGISTRATION ----------------

        with tab2:

            with st.form("register_form"):

                name = st.text_input(
                    "Full name"
                )

                email = st.text_input(
                    "College email",
                    key="reg_email"
                )

                student_id = st.text_input(
                    "Register number / Student ID"
                )

                password = st.text_input(
                    "Create password",
                    type="password",
                    key="reg_pass"
                )

                confirm = st.text_input(
                    "Confirm password",
                    type="password"
                )

                submitted = st.form_submit_button(
                    "Create account",
                    use_container_width=True
                )

                if submitted:

                    if not all([
                        name.strip(),
                        email.strip(),
                        student_id.strip(),
                        password
                    ]):

                        st.error(
                            "Please complete every field."
                        )

                    elif password != confirm:

                        st.error(
                            "Passwords do not match."
                        )

                    elif len(password) < 8:

                        st.error(
                            "Use a password with at least 8 characters."
                        )

                    else:

                        ok, message = register_user(
                            name.strip(),
                            email.strip(),
                            student_id.strip(),
                            password
                        )

                        if ok:

                            st.success(
                                message + " You can now sign in."
                            )

                        else:

                            st.error(message)


# ---------------- MAIN APPLICATION ----------------

def app_screen():

    user = st.session_state.user

    # ---------------- SIDEBAR ----------------

    with st.sidebar:

        st.markdown("## 📚 CampusKart")

        st.caption(
            f"Signed in as **{user['name']}**"
        )

        pages = [
            "Overview",
            "Marketplace",
            "List a book",
            "My activity",
            "Transaction ledger"
        ]

        if user["role"] == "admin":

            pages.append("Admin")

        page = st.radio(
            "Navigation",
            pages
        )

        st.divider()

        st.caption(
            "Campus-exclusive textbook sharing"
        )

        if st.button(
            "Sign out",
            use_container_width=True
        ):

            logout_user()
            st.session_state.user = None
            st.rerun()


    # ==================================================
    # OVERVIEW
    # ==================================================

    if page == "Overview":

        header()

        stats = get_dashboard_stats(
            user["id"]
        )

        cols = st.columns(4)

        labels = [
            "Available books",
            "My listings",
            "My requests",
            "Completed returns"
        ]

        for col, label, value in zip(
            cols,
            labels,
            stats
        ):

            col.metric(
                label,
                value
            )

        first_name = html.escape(
            user["name"].split()[0]
        )

        st.markdown(
            f"### Welcome back, {first_name}!"
        )

        st.write(
            "Explore the marketplace or list a textbook "
            "that another student may need."
        )

        st.info(
            "Tip: Describe the topics covered in your book "
            "to improve search discovery."
        )

        # ---------------- RECENTLY LISTED BOOKS ----------------

        st.markdown("### Recently listed books")

        books = get_books(
            available_only=True
        )[:4]

        if books:

            grid = st.columns(4)

            for col, book in zip(grid, books):

                with col:

                    title = html.escape(
                        str(book["title"])
                    )

                    author = html.escape(
                        str(book["author"] or "Author not specified")
                    )

                    subject = html.escape(
                        str(book["subject"] or "General")
                    )

                    condition = html.escape(
                        str(book["condition"])
                    )

                    book_html = f"""
                    <div class="book-card">
                        <div class="book-icon">📖</div>
                        <b>{title}</b>
                        <p>{author}</p>
                        <small>{subject} · {condition}</small>
                    </div>
                    """

                    col.markdown(
                        book_html,
                        unsafe_allow_html=True
                    )

        else:

            st.info(
                "No books listed yet. Be the first to add one!"
            )


    # ==================================================
    # MARKETPLACE
    # ==================================================

    elif page == "Marketplace":

        st.markdown("## 🔎 Textbook Marketplace")

        query = st.text_input(
            "Search by book, author, subject or what you want to learn",
            placeholder="e.g. calculus practice problems"
        )

        subject_filter = st.text_input(
            "Optional subject filter"
        )

        results = search_books(
            query,
            subject_filter
        )

        if not results:

            st.warning(
                "No matching books found. Try a different description."
            )

        for book in results:

            with st.container(border=True):

                a, b = st.columns([4, 1])

                with a:

                    st.markdown(
                        f"### {book['title']}"
                    )

                    st.write(
                        f"**Author:** {book['author'] or 'Not specified'} "
                        f"· **Subject:** {book['subject'] or 'General'}"
                    )

                    st.write(
                        book["description"] or "No description provided."
                    )

                    st.caption(
                        f"ISBN: {book['isbn'] or 'Not provided'} "
                        f"· Condition: {book['condition']} "
                        f"· Owner: {book['owner_name']}"
                    )

                    st.caption(
                        f"Mode: {book['listing_type'].title()} "
                        f"· Status: {book['status'].replace('_', ' ').title()}"
                    )

                with b:

                    st.metric(
                        "Reputation",
                        f"{book['owner_reputation']:.1f}/5"
                    )

                    if book["owner_id"] == user["id"]:

                        st.info("Your listing")

                    elif book["status"] == "available":

                        if st.button(
                            "Request book",
                            key=f"req_{book['id']}",
                            use_container_width=True
                        ):

                            ok, msg = create_request(
                                book["id"],
                                user["id"]
                            )

                            if ok:

                                st.success(msg)

                            else:

                                st.warning(msg)

                            st.rerun()

                    else:

                        st.button(
                            "Unavailable",
                            key=f"un_{book['id']}",
                            disabled=True,
                            use_container_width=True
                        )


    # ==================================================
    # LIST A BOOK
    # ==================================================

    elif page == "List a book":

        st.markdown("## ➕ List a textbook")

        with st.form("add_book_form"):

            title = st.text_input(
                "Book title *"
            )

            author = st.text_input(
                "Author"
            )

            subject = st.text_input(
                "Subject / course"
            )

            isbn = st.text_input(
                "ISBN (optional)"
            )

            description = st.text_area(
                "Description *",
                placeholder=(
                    "Mention topics, edition, useful chapters, "
                    "or who may benefit from this book."
                )
            )

            c1, c2 = st.columns(2)

            with c1:

                condition = st.selectbox(
                    "Condition",
                    ["Like New", "Good", "Fair"]
                )

            with c2:

                listing_type = st.selectbox(
                    "Sharing option",
                    ["Lend", "Sell", "Swap"]
                )

            submitted = st.form_submit_button(
                "Publish listing",
                use_container_width=True
            )

            if submitted:

                if not title.strip() or not description.strip():

                    st.error(
                        "Book title and description are required."
                    )

                else:

                    add_book(
                        user["id"],
                        title.strip(),
                        author.strip(),
                        subject.strip(),
                        isbn.strip(),
                        description.strip(),
                        condition,
                        listing_type.lower()
                    )

                    st.success(
                        "Your book has been listed!"
                    )

                    st.rerun()


    # ==================================================
    # MY ACTIVITY
    # ==================================================

    elif page == "My activity":

        st.markdown("## 👤 My activity")

        tab1, tab2 = st.tabs([
            "My listings",
            "Borrow requests"
        ])

        # ---------------- MY LISTINGS ----------------

        with tab1:

            books = get_user_books(
                user["id"]
            )

            if not books:

                st.info(
                    "You haven't listed any books yet."
                )

            for book in books:

                with st.container(border=True):

                    st.markdown(
                        f"**{book['title']}** "
                        f"· {book['status'].replace('_', ' ').title()}"
                    )

                    st.caption(
                        f"{book['subject'] or 'General'} "
                        f"· {book['listing_type'].title()} "
                        f"· ISBN {book['isbn'] or '—'}"
                    )

        # ---------------- BORROW REQUESTS ----------------

        with tab2:

            requests = get_requests(user["id"])

            if not requests:

                st.info(
                    "No borrowing requests yet."
                )

            for req in requests:

                with st.container(border=True):

                    st.markdown(
                        f"**{req['title']}**"
                    )

                    st.write(
                        f"Requester: {req['requester_name']} "
                        f"· Owner: {req['owner_name']}"
                    )

                    st.caption(
                        f"Status: {req['status'].title()} "
                        f"· Requested: {req['created_at']}"
                    )

                    if (
                        req["owner_id"] == user["id"]
                        and req["status"] == "pending"
                    ):

                        x, y = st.columns(2)

                        if x.button(
                            "Approve",
                            key=f"approve_{req['id']}"
                        ):

                            update_request(
                                req["id"],
                                "approved"
                            )

                            st.rerun()

                        if y.button(
                            "Decline",
                            key=f"decline_{req['id']}"
                        ):

                            update_request(
                                req["id"],
                                "declined"
                            )

                            st.rerun()

                    if (
                        req["requester_id"] == user["id"]
                        and req["status"] == "approved"
                    ):

                        if st.button(
                            "Mark as returned",
                            key=f"return_{req['id']}"
                        ):

                            return_book(
                                req["id"]
                            )

                            st.success(
                                "Return recorded."
                            )

                            st.rerun()


    # ==================================================
    # TRANSACTION LEDGER
    # ==================================================

    elif page == "Transaction ledger":

        st.markdown("## 🔐 Verified transaction ledger")

        valid, count, message = verify_ledger()

        if valid:

            st.success(
                f"Ledger integrity verified · {count} records"
            )

        else:

            st.error(message)

        st.write(
            "Each completed lending event is linked to the "
            "previous record using SHA-256 hashes. This local "
            "prototype demonstrates tamper-evident records; "
            "it is not a deployed public blockchain."
        )

        ledger_records = get_ledger()

        if not ledger_records:

            st.info(
                "No transaction records available yet."
            )

        for row in ledger_records:

            with st.container(border=True):

                st.markdown(
                    f"**{row['event_type'].replace('_', ' ').title()}** "
                    f"· {row['book_title']}"
                )

                st.caption(
                    f"{row['created_at']} · {row['actor_name']}"
                )

                st.code(
                    row["record_hash"],
                    language="text"
                )


    # ==================================================
    # ADMIN DASHBOARD
    # ==================================================

    elif page == "Admin":

        st.markdown("## ⚙️ Admin panel")

        users = get_all_users()

        st.metric(
            "Registered students",
            len(users)
        )

        for person in users:

            with st.container(border=True):

                x, y = st.columns([4, 1])

                x.write(
                    f"**{person['name']}** "
                    f"· {person['email']} "
                    f"· {person['role']}"
                )

                if (
                    person["role"] != "admin"
                    and y.button(
                        "Make admin",
                        key=f"admin_{person['id']}"
                    )
                ):

                    set_user_role(
                        person["id"],
                        "admin"
                    )

                    st.rerun()


# ---------------- APPLICATION ENTRY POINT ----------------

if st.session_state.user is None:

    auth_screen()

else:

    app_screen()
