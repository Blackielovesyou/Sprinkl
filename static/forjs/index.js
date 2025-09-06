// SIDEBAR
const menuItems = document.querySelectorAll('.menu-item');

// MESSAGES
const messagesNotification = document.querySelector('#messages-notification');
const messages = document.querySelector('.messages');

// THEME
const theme = document.querySelector('#theme');
const themeModal = document.querySelector('.customize-theme');
const fontSizes = document.querySelectorAll('.choose-size span');
var root = document.querySelector(':root');
const colorPallete = document.querySelectorAll('.choose-color span');
const Bg1 = document.querySelector('.bg-1');
const Bg2 = document.querySelector('.bg-2');
const Bg3 = document.querySelector('.bg-3');

//========== SIDEBAR ========== //

// remove active class from all menu items
const changeActiveItem = () => {
    menuItems.forEach(item => {
        item.classList.remove('active');
    });
};

menuItems.forEach(item => {
    item.addEventListener('click', () => {
        changeActiveItem();
        item.classList.add('active');
        if(item.id !== 'notifications'){
            document.querySelector('.notifications-popup').style.display = 'none';
        } else {
            document.querySelector('.notifications-popup').style.display = 'block';
            document.querySelector('#notifications .notification-count').style.display = 'none';
        }
    });
});

//========== MESSAGES ========== //

// highlight messages
messagesNotification.addEventListener('click', () => {
    messages.style.boxShadow = '0 0 1rem var(--color-primary)';
    messagesNotification.querySelector('.notification-count').style.display = 'none';
    setTimeout(() => {
        messages.style.boxShadow = 'none';
    }, 2000);
});

// THEME CUSTOMIZATION

// opens modal
const openThemeModal = () => {
    themeModal.style.display = 'grid';
};

// close modal
const closeThemeModal = (e) => {
    if(e.target.classList.contains('customize-theme')){
        themeModal.style.display = 'none';
    }
};

themeModal.addEventListener('click', closeThemeModal);
theme.addEventListener('click', openThemeModal);

//========== FONT SIZE ========== //

// remove active class
const removeSizeSelector = () => {
    fontSizes.forEach(size => {
        size.classList.remove('active');
    });
};

fontSizes.forEach(size => {
    size.addEventListener('click', () => {
        removeSizeSelector();
        let fontSize;
        size.classList.toggle('active');

        if(size.classList.contains('font-size-1')){
            fontSize = '10px';
            root.style.setProperty('----sticky-top-left', '5.4rem');
            root.style.setProperty('----sticky-top-right', '5.4rem');
        } else if(size.classList.contains('font-size-2')){
            fontSize = '13px';
            root.style.setProperty('----sticky-top-left', '5.4rem');
            root.style.setProperty('----sticky-top-right', '-7rem');
        } else if(size.classList.contains('font-size-3')){
            fontSize = '16px';
            root.style.setProperty('----sticky-top-left', '-2rem');
            root.style.setProperty('----sticky-top-right', '-17rem');
        } else if(size.classList.contains('font-size-4')){
            fontSize = '19px';
            root.style.setProperty('----sticky-top-left', '-5rem');
            root.style.setProperty('----sticky-top-right', '-25rem');
        } else if(size.classList.contains('font-size-5')){
            fontSize = '22px';
            root.style.setProperty('----sticky-top-left', '-12rem');
            root.style.setProperty('----sticky-top-right', '-35rem');
        }
        // change the font size
        document.querySelector('html').style.fontSize = fontSize;
    });
});

// remove active class from colors
const changeActiveColorClass = () => {
    colorPallete.forEach(colorPicker => {
        colorPicker.classList.remove('active');
    });
};

// change primary colors
colorPallete.forEach(color => {
    color.addEventListener('click', () => {
        let primaryHue;
        changeActiveColorClass();

        if(color.classList.contains('color-1')){
            primaryHue = 252;
        } else if(color.classList.contains('color-2')) {
            primaryHue = 52;
        } else if(color.classList.contains('color-3')) {
            primaryHue = 352;
        } else if(color.classList.contains('color-4')) {
            primaryHue = 152;
        } else if(color.classList.contains('color-5')) {
            primaryHue = 202;
        }
        color.classList.add('active');
        root.style.setProperty('--primary-color-hue', primaryHue);
    });
});

// Theme Background
let lightColorLightness, whiteColorLightness, darkColorLightness;

// change background color
const changeBG = () => {
    root.style.setProperty('--light-color-lightness', lightColorLightness);
    root.style.setProperty('--white-color-lightness', whiteColorLightness);
    root.style.setProperty('--dark-color-lightness', darkColorLightness);
};

Bg1.addEventListener('click', () => {
    darkColorLightness = '95%';
    whiteColorLightness = '20%';
    lightColorLightness = '15%';

    // add active class
    Bg2.classList.add('active');
    // remove active class from the others
    Bg2.classList.remove('active');
    Bg3.classList.remove('active');
    // remove customized changes
    window.location.reload();
});

Bg2.addEventListener('click', () => {
    darkColorLightness = '95%';
    whiteColorLightness = '20%';
    lightColorLightness = '15%';

    // add active class
    Bg2.classList.add('active');
    // remove active class from the others
    Bg1.classList.remove('active');
    Bg3.classList.remove('active');
    changeBG();
});

Bg3.addEventListener('click', () => {
    darkColorLightness = '95%';
    whiteColorLightness = '10%';
    lightColorLightness = '0%';

    // add active class
    Bg3.classList.add('active');
    // remove active class from the others
    Bg1.classList.remove('active');
    Bg2.classList.remove('active');
    changeBG();
});


// Handle post creation
document.getElementById('create-post-form').addEventListener('submit', function(e) {
    e.preventDefault();
    const postContent = document.getElementById('create-post').value;

    fetch('/create_post', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: new URLSearchParams({
            'post_content': postContent
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const newPost = data.post;
            const feedContainer = document.getElementById('feeds');
            
            // Create a new post element
            const postElement = document.createElement('div');
            postElement.classList.add('feed');
            postElement.innerHTML = `
                <div class="head">
                    <div class="user">
                        <div class="profile-photo">
                            <img src="${newPost.profile_picture}" alt="Profile Picture">
                        </div>
                        <div class="info">
                            <h3>${newPost.first_name}</h3>
                        </div>
                    </div>
                </div>
                <div class="content">
                    <p>${newPost.content}</p>
                </div>
                <div class="action-buttons">
                    <div class="interaction-buttons">
                        <span><i class='bx bx-heart'></i></span>
                        <span><i class='bx bx-comment-detail'></i></span>
                        <span><i class='bx bx-share'></i></span>
                    </div>
                    <div class="bookmark">
                        <span><i class='bx bx-trash'></i></span>
                    </div>
                </div>
            `;

            // Append the new post to the feed
            feedContainer.insertBefore(postElement, feedContainer.firstChild);
        } else {
            alert('Error creating post: ' + data.message);
        }
    });
});

// Search functionality
document.getElementById("search-input").addEventListener("input", function() {
    const query = this.value.trim();
    if (query) {
        fetch(`/search?query=${query}`)
            .then(res => res.json())
            .then(data => {
                const resultsContainer = document.getElementById("search-results");
                resultsContainer.innerHTML = data.users.map(user => `
                    <div class="request">
                        <div class="info">
                            <div class="profile-photo">
                                <img src="${user[3]}" alt="Profile" class="result-profile-photo">
                            </div>
                            <div>
                                <h5>${user[1]} ${user[2]}</h5>
                                <p class="text-muted">Add them to your friends</p>
                            </div>
                        </div>
                        <div class="action">
                            <button class="btn btn-primary" onclick="addFriend(${user[0]})">Add Friend</button>
                        </div>
                    </div>
                `).join('') || "<p>No users found.</p>";
            });
    } else {
        document.getElementById("search-results").innerHTML = '';
    }
});

function addFriend(receiverId) {
    fetch(`/send_friend_request/${receiverId}`, {
        method: 'POST',
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
            // Assuming sender_data contains sender's username and ID
            addRequestToReceiverRequestsDiv(data.sender_data);
        } else {
            alert(data.message);
        }
    })
    .catch(error => console.error('Error:', error));
}

function openModal() {
    document.getElementById('profileModal').style.display = 'block';
}

function closeModal() {
    document.getElementById('profileModal').style.display = 'none';
}

// Function to trigger the file input when the profile image or change profile link is clicked
function triggerFileInput() {
    document.getElementById("profile-upload").click();
}

// Function to handle the profile picture change
function updateProfilePicture(event) {
    const file = event.target.files[0];

    if (file) {
        const formData = new FormData();
        formData.append("profile_picture", file);

        fetch("/edit_profile", {
            method: "POST",
            body: formData,
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Update the profile image with the new one
                const newProfilePicture = data.new_profile_picture;
                
                // Update profile images across the site
                document.getElementById("profile-photo").src = newProfilePicture;
                document.getElementById("profile-img").src = newProfilePicture;
                document.getElementById("post-profile-photo").src = newProfilePicture;
                
                // Update the profile image in the modal as well
                document.getElementById("modalProfilePicture").src = newProfilePicture;

                alert("Profile picture updated successfully!");
            } else {
                alert(data.message);
            }
        })
        .catch(error => {
            console.error('Error:', error);
            alert("An error occurred while uploading the image.");
        });
    }
}

// Select all message links and custom chat box elements
const messageLinks = document.querySelectorAll('.message-link');
const customChatBox = document.getElementById('custom-chat-box');
const customChatHeaderName = document.getElementById('custom-chat-header-name');
const customChatProfilePhoto = document.getElementById('custom-chat-profile-photo').querySelector('img');
const customChatMessages = document.getElementById('custom-chat-messages');
let receiverId = null;  // We'll set this dynamically when a friend is selected

// Add click event to each message link
messageLinks.forEach(link => {
    link.addEventListener('click', function (e) {
        e.preventDefault();

        // Get friend's data from data attributes
        const friendName = this.getAttribute('data-friend-name');
        const friendPhoto = this.getAttribute('data-friend-photo');
        receiverId = this.getAttribute('data-friend-id');  // Store receiver ID for sending messages

        // Set the chat header name and profile photo
        customChatHeaderName.textContent = friendName;
        customChatProfilePhoto.src = friendPhoto;

        // Show the custom chat box
        customChatBox.style.display = 'block';

        // Load previous messages for this friend
        loadMessages(receiverId);
    });
});

function loadMessages(friendId) {
    // Clear previous messages
    customChatMessages.innerHTML = '';
    console.log(parseInt(friendId));
    fetch(`/get_messages/${friendId}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                console.log("success");
                const sessionUserId = parseInt(document.getElementById('chat-container').getAttribute('data-user-id'));


                data.messages.forEach(message => {
                    const messageDiv = document.createElement('div');
                    messageDiv.classList.add('chat-message');
                    console.log("senderID: "+ message.sender_id + " sessionID: " + sessionUserId);
                    
                    // Compare sender_id with logged-in user's ID
                    if (parseInt(message.sender_id) === sessionUserId) {

                        messageDiv.classList.add('sent'); // Sent messages (align to right)
                    } else {
                        messageDiv.classList.add('received'); // Received messages (align to left)
                    }

                    messageDiv.innerText = message.content;
                    customChatMessages.appendChild(messageDiv);
                });

                // Scroll to the bottom of the chat box
                customChatMessages.scrollTop = customChatMessages.scrollHeight;
            } else {
                alert('Failed to load messages.');
            }
        })
        .catch(error => {
            console.error('Error loading messages:', error);
        });
}


// Add event listener to send message button
document.getElementById('custom-send-button').addEventListener('click', function () {
    const messageContent = document.getElementById('custom-message-input').value.trim();

    if (messageContent && receiverId) {
        // Send message using AJAX
        fetch('/send_message', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                receiver_id: receiverId,
                content: messageContent
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Append message to chat box (right side for sender)
                const newMessage = document.createElement('div');
                newMessage.classList.add('chat-message', 'sent');
                newMessage.innerText = messageContent;
                customChatMessages.appendChild(newMessage);

                // Clear the input field
                document.getElementById('custom-message-input').value = '';

                // Scroll to the latest message
                customChatMessages.scrollTop = customChatMessages.scrollHeight;
            } else {
                alert('Failed to send message');
            }
        })
        .catch(error => console.error('Error:', error));
    }
});
// Close chat box when the close button is clicked
document.getElementById('custom-chat-close-btn').addEventListener('click', function () {
    document.getElementById('custom-chat-box').style.display = 'none';
});
