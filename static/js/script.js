// ================= HERO TYPING EFFECT =================
const text = "Welcome to MyBlog 🚀";
let index = 0;

function typeEffect(){
    const el = document.getElementById("typing-text");

    if(!el) return;

    el.innerHTML = ""; // prevent duplicate text

    function type(){
        if(index < text.length){
            el.innerHTML += text.charAt(index);
            index++;
            setTimeout(type, 60);
        }
    }

    type();
}

window.addEventListener("load", typeEffect);


// ================= DOM LOADED =================
document.addEventListener("DOMContentLoaded", function(){

    // ================= SHOW MORE BLOGS =================
    const btn = document.getElementById("showMoreBtn");

    if(btn){
        btn.addEventListener("click", function(){
            const hiddenBlogs = document.querySelectorAll(".extra-blog");

            hiddenBlogs.forEach(blog=>{
                blog.classList.remove("d-none");
            });

            btn.style.display = "none";
        });
    }

    // ================= SEARCH FUNCTION (FIXED) =================
    const search = document.getElementById("searchBlog");

    if(search){
        search.addEventListener("keyup", function(){
            const value = search.value.toLowerCase();
            const blogs = document.querySelectorAll(".blog-card");

            blogs.forEach(blog=>{
                const text = blog.innerText.toLowerCase();

                if(text.includes(value)){
                    blog.style.display = "flex";  // ✅ FIXED (not block)
                } else {
                    blog.style.display = "none";
                }
            });
        });
    }

});

function goBack(){
    if(document.referrer !== ""){
        window.history.back();
    } else {
        window.location.href = "/";
    }
}
function goBack(){
    window.history.back();
}