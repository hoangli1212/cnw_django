var updateBtns = document.getElementsByClassName("update-cart");
for (i = 0; i < updateBtns.length; i++) {
  updateBtns[i].addEventListener("click", function () {
    var productId = this.dataset.product;
    var action = this.dataset.action;
    console.log("productId", productId, "action", action);
    console.log("user", user);
    if (user === "AnonymousUser") {
      console.log("user not logged in");
    } else {
      updateUserOrder(productId, action);
    }
  });
}

function updateUserOrder(productId, action) {
  console.log("user logged in");

  var url = "/update_item/";

  // Sử dụng phương thức `.json()` để parse dữ liệu JSON
  fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": csrftoken, // Đảm bảo csrftoken được định nghĩa trước
    },
    body: JSON.stringify({ productId: productId, action: action }),
  })
    .then((response) => response.json()) // Gọi .json() thay vì dùng .json
    .then((data) => {
      console.log("data", data);
      // Cập nhật lại giao diện nếu cần thiết, ví dụ:
      location.reload();
    })
    .catch((error) => {
      console.error("Error:", error);
    });
}
