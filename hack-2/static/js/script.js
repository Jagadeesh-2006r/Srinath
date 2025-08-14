// Toggle password visibility
function togglePassword(inputId, icon) {
  const input = document.getElementById(inputId);
  if (input.type === 'password') {
    input.type = 'text';
    icon.innerHTML = '<i class="far fa-eye-slash"></i>';
  } else {
    input.type = 'password';
    icon.innerHTML = '<i class="far fa-eye"></i>';
  }
}

// Show selected file name
function showFileName(input) {
  const fileNameDisplay = document.getElementById('fileName');
  if (input.files.length > 0) {
    fileNameDisplay.textContent = input.files[0].name;
    fileNameDisplay.style.display = 'block';
  } else {
    fileNameDisplay.style.display = 'none';
  }
}

// Show/hide business info fields
document.querySelectorAll('input[name="role"]').forEach(radio => {
  radio.addEventListener('change', function() {
    const businessInfoGroup = document.getElementById('businessInfoGroup');
    const idProofGroup = document.getElementById('idProofGroup');
    
    if (this.value === 'serviceProvider' || this.value === 'enterprise') {
      businessInfoGroup.style.display = 'block';
      idProofGroup.style.display = 'block';
    } else {
      businessInfoGroup.style.display = 'none';
      idProofGroup.style.display = 'none';
    }
  });
});

// Password strength indicator
document.getElementById('password').addEventListener('input', function() {
  const password = this.value;
  const strengthBar = document.getElementById('passwordStrength');
  const strengthItems = [
    document.getElementById('strength1'),
    document.getElementById('strength2'),
    document.getElementById('strength3'),
    document.getElementById('strength4')
  ];
  
  let strength = 0;
  if (password.length >= 8) strength += 1;
  if (password.length >= 12) strength += 1;
  if (/[A-Z]/.test(password)) strength += 1;
  if (/[a-z]/.test(password)) strength += 1;
  if (/[0-9]/.test(password)) strength += 1;
  if (/[^A-Za-z0-9]/.test(password)) strength += 1;
  
  strength = Math.min(strength, 4);
  strengthBar.style.width = `${(strength / 4) * 100}%`;
  
  strengthItems.forEach((item, index) => {
    if (index < strength) {
      item.classList.add('active');
    } else {
      item.classList.remove('active');
    }
  });
});

function validateEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
}

function validatePassword(password) {
  return password.length >= 8 && 
         /[A-Z]/.test(password) && 
         /[a-z]/.test(password) && 
         /[0-9]/.test(password) && 
         /[^A-Za-z0-9]/.test(password);
}

function validatePhone(phone) {
  return /^[\d\s\(\)\-+]{10,15}$/.test(phone);
}

function handleSubmit(event) {
  event.preventDefault();
  let isValid = true;

  document.querySelectorAll('.error-message').forEach(error => error.style.display = 'none');

  const fullName = document.getElementById('fullName').value.trim();
  const email = document.getElementById('email').value.trim();
  const phone = document.getElementById('phone').value.trim();
  const password = document.getElementById('password').value;
  const confirmPassword = document.getElementById('confirmPassword').value;
  const role = document.querySelector('input[name="role"]:checked').value;
  const idProof = document.getElementById('idProof').files[0];
  const businessName = document.getElementById('businessName')?.value.trim();
  const termsAccepted = document.getElementById('terms').checked;

  if (fullName.length < 2) {
    document.getElementById('fullNameError').style.display = 'block';
    isValid = false;
  }

  if (!validateEmail(email)) {
    document.getElementById('emailError').style.display = 'block';
    isValid = false;
  }

  if (!validatePhone(phone)) {
    document.getElementById('phoneError').style.display = 'block';
    isValid = false;
  }

  if (!validatePassword(password)) {
    document.getElementById('passwordError').style.display = 'block';
    isValid = false;
  }

  if (password !== confirmPassword) {
    document.getElementById('confirmPasswordError').style.display = 'block';
    isValid = false;
  }

  if ((role === 'serviceProvider' || role === 'enterprise') && !businessName) {
    isValid = false;
  }

  if ((role === 'serviceProvider' || role === 'enterprise') && !idProof) {
    document.getElementById('idProofError').style.display = 'block';
    isValid = false;
  }

  if (!termsAccepted) {
    document.getElementById('termsError').style.display = 'block';
    isValid = false;
  }

  if (isValid) {
    alert('Registration successful! Welcome to Fix Now.');
    document.getElementById('registrationForm').reset();
    document.getElementById('idProofGroup').style.display = 'none';
    document.getElementById('businessInfoGroup').style.display = 'none';
    document.getElementById('fileName').style.display = 'none';
  }
}




// Toggle password visibility
function togglePassword(inputId, icon) {
  const input = document.getElementById(inputId);
  if (input.type === 'password') {
    input.type = 'text';
    icon.innerHTML = '<i class="far fa-eye-slash"></i>';
  } else {
    input.type = 'password';
    icon.innerHTML = '<i class="far fa-eye"></i>';
  }
}

// Validate email format
function validateEmail(email) {
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return re.test(email);
}

// Form submission handler
function handleLogin(event) {
  event.preventDefault();
  let isValid = true;

  // Reset error messages
  document.querySelectorAll('.error-message').forEach(error => error.style.display = 'none');

  // Get form values
  const email = document.getElementById('loginEmail').value.trim();
  const password = document.getElementById('loginPassword').value;

  // Validate email
  if (!validateEmail(email)) {
    document.getElementById('emailError').style.display = 'block';
    isValid = false;
  }

  // Validate password
  if (password.length < 6) {
    document.getElementById('passwordError').style.display = 'block';
    isValid = false;
  }

  if (isValid) {
    // Send POST request using form submission in Flask
    event.target.submit();
  }
}

// Simulate social login
document.querySelectorAll('.social-btn').forEach(btn => {
  btn.addEventListener('click', function() {
    const provider = this.querySelector('i').className.includes('google') ? 'Google' : 'Microsoft';
    alert(`Logging in with ${provider}...`);
  });
});


// ===== Role-based fields (Business Name & ID Proof) =====
const roleRadios = document.querySelectorAll('input[name="role"]');
const businessGroup = document.getElementById('businessInfoGroup');
const idProofGroup = document.getElementById('idProofGroup');

roleRadios.forEach(radio => {
    radio.addEventListener('change', () => {
        if (radio.value === 'enterprise' || radio.value === 'serviceProvider') {
            businessGroup.style.display = 'block';
            idProofGroup.style.display = 'block';
        } else {
            businessGroup.style.display = 'none';
            idProofGroup.style.display = 'none';
        }
    });
});

// ===== Password toggle show/hide =====
function togglePassword(inputId, iconElement) {
    const input = document.getElementById(inputId);
    const icon = iconElement.querySelector('i');
    if (input.type === 'password') {
        input.type = 'text';
        icon.classList.remove('far', 'fa-eye');
        icon.classList.add('far', 'fa-eye-slash');
    } else {
        input.type = 'password';
        icon.classList.remove('far', 'fa-eye-slash');
        icon.classList.add('far', 'fa-eye');
    }
}

// ===== Password strength bar =====
const passwordInput = document.getElementById('password');
const strengthBar = document.getElementById('passwordStrength');

passwordInput.addEventListener('input', () => {
    const val = passwordInput.value;
    let strength = 0;
    if (val.length >= 8) strength++;
    if (/[A-Z]/.test(val)) strength++;
    if (/[0-9]/.test(val)) strength++;
    if (/[\W]/.test(val)) strength++;
    strengthBar.style.width = `${strength * 25}%`;
});

// ===== File upload display =====
function showFileName(input) {
    const fileName = input.files[0]?.name || '';
    document.getElementById('fileName').textContent = fileName;
}

// ===== Optional: Form submit handler (example) =====
function handleSubmit(event) {
    // You can do client-side validation here
    // event.preventDefault(); // uncomment if you want to prevent actual submission for testing
}
