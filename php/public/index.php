<?php

declare(strict_types=1);

$root = getenv('APP_ROOT');
if (!is_string($root) || $root === '') {
    $root = dirname(__DIR__, 2) . '/php';
}

require $root . '/bootstrap.php';
